#include <Arduino.h>
#include "esp_camera.h"
#include <WiFi.h>
#include <PubSubClient.h>
#include "board_config.h"

// ===== WiFi: same hotspot as the main ESP32 =====
const char* ssid = "Your_Wifi/Hotspot";
const char* password = "Your_Password";

// ===== MQTT =====
const char* mqtt_server = "broker.hivemq.com";
const int   mqtt_port   = 1883;
const char* TOPIC_IP     = "robot/camera/ip";
const char* TOPIC_STATUS = "robot/camera/status";

WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);

void startCameraServer();
void setupLedFlash();

unsigned long lastMqttTry = 0;
unsigned long lastPublish = 0;
unsigned long lastWifiCheck = 0;

void publishIP() {
  String ip = WiFi.localIP().toString();
  mqtt.publish(TOPIC_IP, ip.c_str(), true);      // retained
  mqtt.publish(TOPIC_STATUS, "online", true);    // retained
}

void mqttConnect() {
  if (mqtt.connected()) return;
  if (millis() - lastMqttTry < 5000) return;
  lastMqttTry = millis();

  String clientId = "SolarBotCam-" + String((uint32_t)ESP.getEfuseMac(), HEX);
  // Will message: broker marks camera "offline" if it disappears
  if (mqtt.connect(clientId.c_str(), TOPIC_STATUS, 0, true, "offline")) {
    Serial.println("MQTT connected");
    publishIP();
    lastPublish = millis();
  } else {
    Serial.print("MQTT failed, rc=");
    Serial.println(mqtt.state());
  }
}

void setup() {
  Serial.begin(115200);
  Serial.setDebugOutput(true);
  Serial.println();
  Serial.println("Starting ESP32-CAM...");

  camera_config_t config = {};
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;
  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;
  config.pin_sccb_sda = SIOD_GPIO_NUM;
  config.pin_sccb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;
  config.xclk_freq_hz = 20000000;
  config.frame_size = FRAMESIZE_UXGA;
  config.pixel_format = PIXFORMAT_JPEG;
  config.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
  config.fb_location = CAMERA_FB_IN_PSRAM;
  config.jpeg_quality = 12;
  config.fb_count = 1;

  if (psramFound()) {
    config.jpeg_quality = 10;
    config.fb_count = 2;
    config.grab_mode = CAMERA_GRAB_LATEST;
  } else {
    config.frame_size = FRAMESIZE_SVGA;
    config.fb_location = CAMERA_FB_IN_DRAM;
  }

  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("Camera init failed: 0x%x\n", err);
    delay(3000);
    ESP.restart();
  }

  sensor_t* s = esp_camera_sensor_get();
  if (s->id.PID == OV3660_PID) {
    s->set_vflip(s, 1);
    s->set_brightness(s, 1);
    s->set_saturation(s, -2);
  }
  s->set_framesize(s, FRAMESIZE_QVGA);   // VGA try karna ho to FRAMESIZE_VGA

#if defined(LED_GPIO_NUM)
  setupLedFlash();
#endif

  // ===== WiFi (DHCP: IP hotspot khud dega) =====
  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);
  WiFi.setAutoReconnect(true);
  WiFi.begin(ssid, password);

  Serial.print("Connecting to WiFi");
  unsigned long t0 = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - t0 < 20000) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();

  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi failed, restarting...");
    delay(3000);
    ESP.restart();
  }

  Serial.print("ESP32-CAM IP: ");
  Serial.println(WiFi.localIP());

  mqtt.setServer(mqtt_server, mqtt_port);
  startCameraServer();

  Serial.print("Direct Stream: http://");
  Serial.print(WiFi.localIP());
  Serial.println(":81/stream");
}

void loop() {
  if (millis() - lastWifiCheck >= 5000) {
    lastWifiCheck = millis();
    if (WiFi.status() != WL_CONNECTED) {
      Serial.println("WiFi lost, reconnecting...");
      WiFi.reconnect();
    }
  }

  if (WiFi.status() == WL_CONNECTED) {
    mqttConnect();
    mqtt.loop();
    if (mqtt.connected() && millis() - lastPublish >= 10000) {
      lastPublish = millis();
      publishIP();     // har 10 second IP dobara bhejta hai
    }
  }
  delay(20);
}
