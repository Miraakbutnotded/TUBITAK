# ESP32 Setup Guide

## Hardware Specifications
- **Microcontroller**: ESP32 (Dual-core Xtensa LX6)
- **Operating Voltage**: 3.3V (5V tolerant on some pins - check datasheet!)
- **GPIO Pins**: 34 (more than Arduino Uno's 14)
- **PWM Channels**: 16 (for servo control)
- **Communication**: UART, I2C, SPI, WiFi, Bluetooth

## Pin Configuration Recommendations

### Servo Connections
```
Pan Servo (Yaw):   GPIO 18 (PWM Channel 0)
Tilt Servo (Pitch): GPIO 19 (PWM Channel 1)
```

### Firing Mechanism
```
Fire Control:      GPIO 21 (or relay control)
```

### Optional Sensors
```
Emergency Stop:    GPIO 22 (button input with pull-up)
Status LED:        GPIO 2 (built-in LED on most ESP32 boards)
```

## ESP32 Code Example (Arduino IDE)

```cpp
#include <ESP32Servo.h>

// Create servo objects
Servo yawServo;
Servo pitchServo;

// Pin definitions
#define YAW_PIN 18
#define PITCH_PIN 19
#define FIRE_PIN 21
#define LED_PIN 2

void setup() {
  // Initialize serial at 115200 baud (ESP32 standard)
  Serial.begin(115200);
  
  // Wait for serial connection
  while (!Serial) {
    delay(10);
  }
  
  // Attach servos
  yawServo.attach(YAW_PIN);
  pitchServo.attach(PITCH_PIN);
  
  // Setup fire control
  pinMode(FIRE_PIN, OUTPUT);
  digitalWrite(FIRE_PIN, LOW);
  
  // Setup status LED
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, HIGH); // Signal ready
  
  // Send ready message
  Serial.println("ESP32_READY");
}

void loop() {
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    command.trim();
    
    if (command.startsWith("YAW:")) {
      // Parse: YAW:90,PITCH:45
      int yawStart = command.indexOf("YAW:") + 4;
      int yawEnd = command.indexOf(",");
      int pitchStart = command.indexOf("PITCH:") + 6;
      
      int yaw = command.substring(yawStart, yawEnd).toInt();
      int pitch = command.substring(pitchStart).toInt();
      
      // Move servos
      yawServo.write(yaw);
      pitchServo.write(pitch);
      
      Serial.println("OK");
    }
    else if (command == "FIRE") {
      // Trigger firing mechanism
      digitalWrite(FIRE_PIN, HIGH);
      delay(100); // Pulse duration
      digitalWrite(FIRE_PIN, LOW);
      
      Serial.println("OK");
    }
    else if (command == "STATUS") {
      // Send status information
      Serial.print("YAW:");
      Serial.print(yawServo.read());
      Serial.print(",PITCH:");
      Serial.println(pitchServo.read());
    }
  }
}
```

## Installation Steps

### 1. Install Arduino IDE & ESP32 Board Support
1. Download Arduino IDE from arduino.cc
2. Open Arduino IDE → File → Preferences
3. Add to "Additional Board Manager URLs":
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
4. Tools → Board → Boards Manager → Search "ESP32" → Install

### 2. Install Required Libraries
- **ESP32Servo**: For servo control (Tools → Manage Libraries → Search "ESP32Servo")

### 3. Upload Code
1. Connect ESP32 via USB
2. Select: Tools → Board → ESP32 Dev Module (or your specific board)
3. Select: Tools → Port → COM3 (or appropriate port)
4. Click Upload button

### 4. Verify Connection
Open Serial Monitor (115200 baud) and check for "ESP32_READY" message

## Python-Side Setup

### Install pyserial (if not already installed)
```bash
pip install pyserial
```

### Test Connection
```python
import serial
import time

# Connect to ESP32
ser = serial.Serial('COM3', 115200, timeout=1)
time.sleep(2)  # Wait for ESP32 to boot

# Read ready message
if ser.in_waiting:
    print(ser.readline().decode().strip())

# Test servo command
ser.write(b"YAW:90,PITCH:45\n")
response = ser.readline().decode().strip()
print(f"Response: {response}")

ser.close()
```

## WiFi Communication (Optional)

If you want to use WiFi instead of USB serial:

### ESP32 Code (WiFi Mode)
```cpp
#include <WiFi.h>
#include <WebServer.h>

const char* ssid = "ESP32_Turret";
const char* password = "your_password";

WebServer server(80);

void setup() {
  // Create WiFi Access Point
  WiFi.softAP(ssid, password);
  IPAddress IP = WiFi.softAPIP();
  Serial.print("AP IP address: ");
  Serial.println(IP);
  
  // Setup web server endpoints
  server.on("/aim", handleAim);
  server.on("/fire", handleFire);
  server.begin();
}

void loop() {
  server.handleClient();
}

void handleAim() {
  if (server.hasArg("yaw") && server.hasArg("pitch")) {
    int yaw = server.arg("yaw").toInt();
    int pitch = server.arg("pitch").toInt();
    
    yawServo.write(yaw);
    pitchServo.write(pitch);
    
    server.send(200, "text/plain", "OK");
  } else {
    server.send(400, "text/plain", "Missing parameters");
  }
}
```

### Python Code (WiFi Mode)
```python
import requests

ESP32_IP = "192.168.4.1"

def aim(yaw, pitch):
    response = requests.get(f"http://{ESP32_IP}/aim?yaw={yaw}&pitch={pitch}")
    return response.text == "OK"

def fire():
    response = requests.get(f"http://{ESP32_IP}/fire")
    return response.text == "OK"
```

## Troubleshooting

### ESP32 Not Detected
- Install CP210x or CH340 USB driver (depends on your ESP32 board)
- Try different USB cable (some are power-only)
- Press and hold BOOT button while uploading

### Servos Jittering
- Use external power supply for servos (ESP32 can't provide enough current)
- Add 100µF-1000µF capacitor across servo power supply
- Keep servo wires short to reduce noise

### WiFi Connection Issues
- Check antenna is properly connected (if external)
- Keep ESP32 away from metal objects
- Use 2.4GHz WiFi only (ESP32 doesn't support 5GHz)

## Power Considerations

[WARNING] **IMPORTANT**: ESP32 GPIO pins output 3.3V, not 5V like Arduino!

- Most servos work with 3.3V logic signals
- If servos don't respond, use a level shifter to convert 3.3V → 5V
- **Never connect 5V directly to ESP32 GPIO pins** (except 5V-tolerant pins)
- Power servos from external 5V/6V supply, not from ESP32's 5V pin
- ESP32 can typically provide 500mA max from 5V pin (shared with USB)

## Advantages of ESP32 over Arduino

1. **Faster Communication**: 115200 baud vs 9600 baud
2. **Wireless Control**: Built-in WiFi and Bluetooth
3. **More Processing Power**: Dual-core 240MHz vs single-core 16MHz
4. **More Memory**: 520KB RAM vs 2KB RAM
5. **More Pins**: 34 GPIO vs 14 digital pins
6. **Better PWM**: 16 channels with higher resolution

## Next Steps

1. [YES] Update `config.py` with correct COM port and baud rate (115200)
2. [YES] Upload ESP32 code to your board
3. [YES] Test servo movement with simple Python script
4. [YES] Integrate with main turret system
5. [ ] Optional: Implement WiFi control for wireless operation
