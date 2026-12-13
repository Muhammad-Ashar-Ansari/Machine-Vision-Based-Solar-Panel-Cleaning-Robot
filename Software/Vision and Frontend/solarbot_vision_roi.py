import cv2
import numpy as np
import urllib.request
import ipaddress
import threading
import time
import json
from pathlib import Path
from collections import deque
import paho.mqtt.client as mqtt

BROKER = 'broker.hivemq.com'
CAM_TOPIC = 'robot/camera/ip'
ROI_FILE = Path(__file__).with_name('solarbot_roi.json')
lock = threading.Lock()
camera_ip = None

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        client.subscribe(CAM_TOPIC)
        print('MQTT connected; waiting for camera IP')

def on_message(client, userdata, msg):
    global camera_ip
    try:
        ip = ipaddress.IPv4Address(msg.payload.decode().strip())
        if ip.is_private and not ip.is_loopback and not ip.is_link_local:
            with lock:
                camera_ip = str(ip)
    except ValueError:
        pass

def capture_frame(ip):
    with urllib.request.urlopen(f'http://{ip}/capture', timeout=5) as response:
        frame = cv2.imdecode(np.frombuffer(response.read(), dtype=np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        raise ValueError('Invalid camera image')
    return frame

def classify(p):
    if p < 5: return 'CLEAN', (0,255,0), 'No cleaning required'
    if p < 20: return 'LIGHT DUST', (0,255,255), 'Dry brush'
    if p < 40: return 'MODERATE DUST', (0,165,255), 'Brush + water'
    return 'HEAVY DUST', (0,0,255), 'Brush + soap + water'

def valid_polygon(points, shape):
    h, w = shape[:2]
    p = np.asarray(points, dtype=np.int32)
    return (p.shape == (4,2) and np.all(p >= 0) and
            np.all(p[:,0] < w) and np.all(p[:,1] < h) and
            cv2.isContourConvex(p) and cv2.contourArea(p) >= 100)

def select_roi(frame, ip, reuse=True):
    h,w = frame.shape[:2]
    points = []
    if reuse:
        try:
            saved = json.loads(ROI_FILE.read_text())
            if saved['ip'] == ip and saved['shape'] == [h,w] and valid_polygon(saved['points'], frame.shape):
                points = [tuple(p) for p in saved['points']]
        except (OSError, ValueError, KeyError, TypeError):
            pass
    name = 'Select panel ROI - Enter confirm, R reset, Q quit'
    cv2.namedWindow(name, cv2.WINDOW_AUTOSIZE)
    def click(event,x,y,flags,param):
        if event == cv2.EVENT_LBUTTONDOWN and len(points)<4:
            points.append((x,y))
    cv2.setMouseCallback(name, click)
    print('Select corners: top-left, top-right, bottom-right, bottom-left. Enter confirms; R resets.')
    try:
        while True:
            view = frame.copy()
            for i,p in enumerate(points):
                cv2.circle(view,p,4,(0,255,0),-1)
                cv2.putText(view,str(i+1),p,cv2.FONT_HERSHEY_SIMPLEX,.5,(0,255,0),1)
            if len(points)>1:
                cv2.polylines(view,[np.array(points,np.int32)],len(points)==4,(0,255,0),2)
            cv2.imshow(name,view)
            key=cv2.waitKey(30)&255
            if key==ord('q') or cv2.getWindowProperty(name,cv2.WND_PROP_VISIBLE)<1:
                raise KeyboardInterrupt
            if key==ord('r'): points.clear()
            if key in (10,13):
                if not valid_polygon(points,frame.shape):
                    print('Select four valid corners in order. Press R to retry.')
                    continue
                p=np.array(points,np.int32)
                roi=np.zeros((h,w),np.uint8)
                cv2.fillPoly(roi,[p],255)
                try:
                    ROI_FILE.write_text(json.dumps({'ip':ip,'shape':[h,w],'points':points}))
                except OSError as e:
                    print('ROI could not be saved:',e)
                return roi,p
    finally:
        cv2.destroyWindow(name)

def calibrate(ip,reuse=True):
    input('Keep panel clean and camera stationary, then press Enter: ')
    frame=capture_frame(ip)
    roi,points=select_roi(frame,ip,reuse)
    return cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY),roi,points

def measure(reference,gray,roi):
    diff=cv2.bitwise_and(cv2.absdiff(reference,gray),roi)
    _,mask=cv2.threshold(diff,25,255,cv2.THRESH_BINARY)
    raw=100*cv2.countNonZero(mask)/cv2.countNonZero(roi)
    return raw,diff,mask

def main():
    client=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect=on_connect
    client.on_message=on_message
    client.connect_async(BROKER,1883,60)
    client.loop_start()
    samples=deque(maxlen=5)
    last_publish=0
    reference=None
    reference_ip=None
    try:
        while camera_ip is None: time.sleep(.5)
        while True:
            try:
                with lock: ip=camera_ip
                if reference is None or reference_ip!=ip:
                    print('Camera IP:',ip)
                    reference,roi,points=calibrate(ip)
                    reference_ip=ip
                    samples.clear()
                current=capture_frame(ip)
                gray=cv2.cvtColor(current,cv2.COLOR_BGR2GRAY)
                if gray.shape!=reference.shape:
                    reference=None
                    continue
                raw,diff,mask=measure(reference,gray,roi)
                samples.append(raw)
                dust=sum(samples)/len(samples)
                status,color,recommendation=classify(dust)
                preview=current.copy()
                preview[roi==0]=(preview[roi==0]*.35).astype(np.uint8)
                cv2.polylines(preview,[points],True,(0,255,0),2)
                view=cv2.resize(preview,(640,480))
                view=cv2.copyMakeBorder(view,155,0,0,0,cv2.BORDER_CONSTANT,value=(0,0,0))
                cv2.putText(view,f'Dust Level: {dust:.1f}%',(10,40),cv2.FONT_HERSHEY_SIMPLEX,1,color,2)
                cv2.putText(view,f'Status: {status}',(10,85),cv2.FONT_HERSHEY_SIMPLEX,.9,color,2)
                cv2.rectangle(view,(10,110),(610,135),(50,50,50),-1)
                cv2.rectangle(view,(10,110),(10+int(dust*6),135),color,-1)
                cv2.imshow('SolarBot PK - Dust Detection',view)
                cv2.imshow('Difference',diff)
                cv2.imshow('Dust Mask',mask)
                if client.is_connected() and time.monotonic()-last_publish>=1:

                    payload = {
                        "dust_pct": round(dust, 2),
                        "status": status,
                        "recommendation": recommendation
                    }

                    client.publish(
                        "robot/vision/dust",
                        json.dumps(payload),
                        qos=1,
                        retain=False
                    )

                    print(f'Dust: {dust:.1f}% | {status} | {recommendation}')
                    last_publish = time.monotonic()
                key=cv2.waitKey(1)&255
                if key==ord('q'): break
                if key in (ord('r'),ord('p')):
                    # Stop publishing until clean reference is confirmed.
                    reference=None
                    reference,roi,points=calibrate(ip,reuse=key==ord('r'))
                    reference_ip=ip
                    samples.clear()
            except Exception as e:
                print('Capture error:',e)
                samples.clear()
                if cv2.waitKey(100)&255==ord('q'): break
                time.sleep(.5)
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        client.disconnect()
        client.loop_stop()

if __name__=='__main__':
    main()
