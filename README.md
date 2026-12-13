
# 🤖 SolarBot PK — Machine Vision-Based Solar Panel Cleaning Robot

**Final Year Project 2026 | Department of Mechatronic Engineering | MUET, Jamshoro**

![Status](https://img.shields.io/badge/Project-Completed-brightgreen)
![ESP32](https://img.shields.io/badge/Hardware-ESP32-blue)
![Python](https://img.shields.io/badge/Python-OpenCV-yellow)
![MQTT](https://img.shields.io/badge/Communication-MQTT-purple)
![Thesis](https://img.shields.io/badge/Thesis-Submitted-success)

## 📌 Project Overview

SolarBot PK is a machine vision-based solar panel cleaning robot developed as a Final Year Project at Mehran University of Engineering and Technology (MUET), Jamshoro.

The system integrates robotics, machine vision, embedded systems, and IoT to enable intelligent dust estimation, real-time monitoring, and remotely controlled solar panel cleaning.

An ESP32-CAM captures images of the solar panel surface, while a Python and OpenCV-based vision algorithm estimates dust levels and recommends suitable cleaning methods.

The operator remotely controls the robot through an MQTT-based web dashboard.

## 💡 Project Motivation

The idea originated from a real-life problem: manually cleaning rooftop solar panels every month using a stool and a pressure water gun.

Traditional cleaning methods are time-consuming, physically demanding, and potentially unsafe.

SolarBot PK was developed to address these challenges through a practical robotic solution that reduces manual intervention and supports condition-based cleaning.

## ✨ Key Features

- Wi-Fi-based remote operation
- Real-time camera monitoring
- Machine vision-based dust estimation
- Region of Interest (ROI) selection
- Intelligent cleaning recommendations
- MQTT-based wireless communication
- Web-based control and monitoring dashboard
- Differential-drive locomotion
- Motorized cylindrical rotating brush
- Independent water and soap spraying systems
- Emergency stop functionality
- Operation on inclined solar panels

## ⚙️ System Architecture

### Machine Vision and Monitoring

ESP32-CAM → Wi-Fi → Python/OpenCV → ROI-Based Dust Estimation → MQTT → Web Dashboard

### Robot Control

Web Dashboard → MQTT Broker → ESP32 → Motor Drivers and Relays → Motors, Brush and Pumps

The vision system recommends suitable cleaning methods, while the operator retains control over robot movement and cleaning mechanisms.

## 🧠 Machine Vision Algorithm

The dust estimation algorithm follows these steps:

1. Capture a clean reference image.
2. Select a four-corner Region of Interest (ROI).
3. Capture the current solar panel image.
4. Convert both images to grayscale.
5. Calculate absolute image differences.
6. Apply pixel intensity thresholding.
7. Calculate the percentage of changed pixels within the ROI.
8. Smooth the estimated dust percentage using a moving average.
9. Classify the dust level.
10. Publish the results and cleaning recommendation through MQTT.

### Dust Estimation Formula

Dust (%) = (Changed Pixels / Total ROI Pixels) × 100

### Cleaning Recommendations

| Estimated Dust Level | Classification | Recommended Action |
|---|---|---|
| Below 5% | Clean | No cleaning required |
| 5% – Below 20% | Light Dust | Dry brushing |
| 20% – Below 40% | Moderate Dust | Brush + Water |
| 40% and above | Heavy Dust | Brush + Soap + Water |

The calculated dust percentage represents an image-based indicator rather than a calibrated physical measurement of dust mass.

## 🔧 Hardware Components

| Component | Function |
|---|---|
| ESP32 | Main robotic controller |
| ESP32-CAM | Image acquisition and visual monitoring |
| L298N | Locomotion motor driver |
| BTS7960 | Brush motor driver |
| JGB37-550 DC Geared Motors | Robot locomotion |
| DC Brush Motor | Rotating brush operation |
| LM2596 Buck Converter | Voltage regulation |
| 12V DC Pumps | Water and soap spraying |
| 5V Relay Modules | Pump switching |
| BC547 NPN Transistors | Relay control interface |
| 12V 7Ah Battery | Power supply |
| Cylindrical Rotating Brush | Solar panel cleaning |
| Rubber-Treaded Locomotion | Traction and movement |
| Acrylic Chassis | Mechanical structure |

## 🛠️ Technology Stack

### Embedded Systems
- ESP32
- ESP32-CAM
- Arduino IDE
- Embedded C/C++

### Machine Vision
- Python
- OpenCV
- NumPy
- Digital Image Processing
- ROI-Based Image Analysis

### IoT and Communication
- MQTT Protocol
- HiveMQ Broker
- Wi-Fi Communication
- Eclipse Paho
- Node-RED

### Web Development
- HTML
- CSS
- JavaScript
- Paho MQTT JavaScript Client

### Mechanical Design and Simulation
- SolidWorks
- Proteus
- 3D CAD Modeling
- Mechanical Fabrication

## 📊 Experimental Results

### Cleaning Performance

| Dust Condition | Before Cleaning | After Cleaning | Relative Reduction |
|---|---:|---:|---:|
| Light Dust | 8.3% | 0.0% | 100% |
| Moderate Dust | 23.4% | 1.0% | 95.73% |
| Heavy Dust | 65.4% | 1.2% | 98.17% |

**Average estimated dust reduction: approximately 97.97%.**

All three post-cleaning readings were below the 5% clean threshold.

### Electrical Performance

| Parameter | Before Cleaning | After Cleaning |
|---|---:|---:|
| Voltage | 12.00 V | 12.56 V |
| Current | 0.16 A | 0.21 A |
| Load Power | 1.92 W | 2.64 W |

**Observed load power improvement: 37.38%.**

Measurements were obtained using a 12V DC fan load. Irradiance and temperature were not independently controlled; therefore, these results represent observed load power improvement under the tested conditions rather than a calibrated photovoltaic efficiency measurement.

### Functional Testing

- 9/9 reported hardware functionality tests passed.
- 11/11 reported integrated system checks passed.
- Successful operation on an 18° inclined solar panel.
- Real-time dust estimation and cleaning recommendations validated.
- Remote movement and cleaning mechanisms successfully tested.

## ✅ Project Status

**Successfully Completed — December 2026**

- [x] Literature review and research
- [x] Mechanical design and 3D CAD modeling
- [x] Component selection
- [x] ESP32 firmware development
- [x] ESP32-CAM integration
- [x] Wi-Fi and MQTT communication
- [x] Web-based control dashboard
- [x] Motor and pump control
- [x] Machine vision algorithm development
- [x] Mechanical fabrication
- [x] Electrical and hardware integration
- [x] Integrated system testing
- [x] Testing on an actual solar panel
- [x] Cleaning performance evaluation
- [x] Final project presentation
- [x] Research poster completion
- [x] Final thesis submission

## ⚠️ Current Limitations

- Robot navigation requires operator control.
- Dust estimation is sensitive to lighting and camera alignment.
- Image-based dust estimation is not calibrated against physical dust mass.
- Fully autonomous navigation and edge detection are not implemented.
- Long-term outdoor reliability requires further evaluation.
- Public MQTT broker usage requires improved security for practical deployment.

## 🚀 Future Development

- Autonomous navigation and edge detection
- Closed-loop motor speed control
- Adaptive brush speed and liquid dispensing
- Automatic cleaning decisions and execution
- Automatic stopping when the panel is clean
- Automatic charging and liquid-refill docking station
- Secure MQTT communication
- IoT-based fleet monitoring
- Condition-based cleaning schedules
- Large-scale solar farm deployment

## 🎓 Academic Information

**Thesis Title:**  
Design and Development of Machine Vision-Based Solar Panel Cleaning Robot

**Project Name:** SolarBot PK

**University:** Mehran University of Engineering and Technology (MUET), Jamshoro

**Department:** Mechatronic Engineering

**Batch:** 2022

**Completion:** December 2026

**Thesis Status:** Successfully Submitted

## 👥 Project Team

| Name | Roll Number | Role |
|---|---|---|
| Muhammad Ashar Ansari | 22MTE039 | Group Leader |
| Muhammad Abdullah | 22MTE041 | Team Member |
| Muhammad Sameed | 22MTE101 | Team Member |

## 👨‍🏫 Supervision

**Supervisor:** Dr. Shadi Khan Baloch

**Co-Supervisor:** Engr. Muhammad Taha Ansari

## 📄 Documentation

The project documentation includes:

- Final Year Project Thesis
- Research Poster
- Final Project Presentation
- Components List
- Mechanical CAD Design
- Circuit and Wiring Documentation
- ESP32 Firmware
- ESP32-CAM Firmware
- Python Machine Vision Algorithm
- Web Control Dashboard
- Experimental Testing Results

## 🙏 Acknowledgements

We express our sincere gratitude to our supervisors, faculty members, teammates, and everyone who supported us throughout the research, development, and successful completion of this project.

---

**SolarBot PK — From a real-life problem to a practical engineering solution.**

*Developed with dedication at the Department of Mechatronic Engineering, MUET, Jamshoro, Pakistan.*

⭐ If you find this project interesting, consider starring the repository!
