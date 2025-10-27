# 🧪 Testing Guide - Step by Step

## Quick Start Testing (3 Steps)

### Step 1: Install Dependencies

**Option A: Using Virtual Environment (Recommended)**
```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install packages
pip install opencv-python ultralytics pyserial numpy
```

**Option B: Using System Python (Windows)**
```bash
pip install opencv-python ultralytics pyserial numpy
```

**Option C: Install from requirements.txt**
```bash
pip install -r requirements.txt
```

---

### Step 2: Test Camera (No Hardware Needed)

```bash
python test_camera.py
```

**What this does:**
- Opens your webcam
- Displays live feed with FPS counter
- Shows a crosshair at center
- Press 'q' to quit

**Expected Result:**
- Camera window opens showing live feed
- Green crosshair in center
- FPS displayed in top-left
- No errors

**If it fails:**
- Try changing `CAMERA_INDEX` in `config.py` (try 0, 1, 2)
- Make sure no other program is using the camera
- Check if camera is connected

---

### Step 3: Test All Components (No Hardware Needed)

```bash
python test_system.py
```

**What this does:**
- Tests all modules can be imported
- Initializes all components
- Tests utility functions
- Tests aiming calculations
- Tests tracker
- Tests threat analyzer

**Expected Result:**
```
Testing Air Defense Turret System Components...
============================================================

[Test 1] Importing modules...
✓ All modules imported successfully

[Test 2] Initializing components...
✓ ObjectDetector initialized
✓ TargetTracker initialized
✓ ThreatAnalyzer initialized
✓ AimingSystem initialized
✓ TurretController initialized

[Test 3] Testing utility functions...
✓ calculate_distance_2d
✓ calculate_center
✓ format_angle: +45.5°

[Test 4] Testing aiming system...
✓ pixel_to_angle: yaw=0.00°, pitch=0.00°
✓ constrain_angles: (90, 80)
✓ smooth_angles: (3.0, 6.0)

[Test 5] Testing tracker...
✓ Tracker updated, 1 tracks active
✓ get_target_velocity: (0, 0)
✓ predict_position: (150.0, 150.0)

[Test 6] Testing threat analyzer...
✓ calculate_threat_score: 0.xxx
✓ select_target: 0
✓ estimate_distance: xxx.xm

============================================================
All tests passed! ✓
============================================================
```

---

### Step 4: Run Main System (Camera Required)

```bash
python main.py
```

**What this does:**
- Initializes all components
- Opens camera feed
- Detects objects in real-time
- Tracks moving objects
- Calculates threat levels
- Shows aiming solution
- **Note:** Won't actually move servos unless ESP32 is connected

**Expected Result:**
- Window opens showing camera feed with detections
- Objects are detected and boxed in green
- Moving objects show colored trails
- System status shows "DISARMED"
- FPS counter in bottom-left

**Keyboard Controls:**
- `q` - Quit
- `e` - Emergency stop
- `f` - Manual fire (when target locked)
- `a` - Arm/disarm system
- `d` - Toggle debug visualization

**What you should see:**
1. Green bounding boxes around detected objects
2. Red trails showing object movement paths
3. Crosshair at center of frame
4. When object is selected as target:
   - Red crosshair on target
   - "TARGET LOCKED" message
   - Yaw/Pitch angles displayed

---

## Testing Scenarios

### Scenario 1: Test Detection Only
**Goal:** Verify YOLO is detecting objects

**Steps:**
1. Run `python main.py`
2. Hold up objects in front of camera:
   - Phone (might detect as "cell phone")
   - Person's face
   - Remote control
   - Any moving object
3. Look for green bounding boxes
4. Check detection confidence scores

**Success:** Objects are boxed with labels and confidence scores

---

### Scenario 2: Test Tracking
**Goal:** Verify objects are tracked across frames

**Steps:**
1. Run `python main.py`
2. Move an object slowly across the camera view
3. Look for colored trail following the object
4. Object should maintain same color as it moves

**Success:** Trail appears behind moving objects

---

### Scenario 3: Test Threat Selection
**Goal:** Verify highest priority target is selected

**Steps:**
1. Run `python main.py`
2. Place multiple objects in view
3. The closest/fastest object should be selected
4. Look for red crosshair on selected target
5. Check "TARGET LOCKED" message appears

**Success:** System locks onto the most threatening target

---

### Scenario 4: Test Aiming Calculations
**Goal:** Verify angles are calculated correctly

**Steps:**
1. Run `python main.py`
2. Move object left → Yaw should be negative
3. Move object right → Yaw should be positive
4. Move object up → Pitch should be positive
5. Move object down → Pitch should be negative
6. Move object to center → Both angles should be near 0°

**Success:** Angles change appropriately with object position

---

## Testing with ESP32 Hardware

### Prerequisites
1. ESP32 programmed with turret code (see ESP32_SETUP.md)
2. Servos connected to ESP32
3. ESP32 connected to computer via USB

### Step 1: Find COM Port

**Windows:**
```bash
# Open Device Manager → Ports (COM & LPT)
# Look for "USB Serial Port (COM3)" or similar
```

**Linux:**
```bash
ls /dev/ttyUSB*
# Usually /dev/ttyUSB0
```

### Step 2: Update config.py
```python
# Set your COM port
SERIAL_PORT = 'COM3'  # Windows
# or
SERIAL_PORT = '/dev/ttyUSB0'  # Linux
```

### Step 3: Test Connection
```python
# Quick test script
import serial
import time

ser = serial.Serial('COM3', 115200, timeout=1)
time.sleep(2)  # Wait for ESP32 boot
ser.write(b"YAW:90,PITCH:90\n")
print(ser.readline())  # Should print "OK"
ser.close()
```

### Step 4: Run Full System
```bash
python main.py
```

**Expected:**
- System connects to ESP32
- Servos move to track detected objects
- Press 'a' to arm
- Press 'f' to fire (when target locked)

---

## Troubleshooting

### Problem: "Import cv2 could not be resolved"
**Solution:**
```bash
pip install opencv-python
```

### Problem: "Import serial could not be resolved"
**Solution:**
```bash
pip install pyserial
```

### Problem: "No module named 'ultralytics'"
**Solution:**
```bash
pip install ultralytics
```

### Problem: Camera won't open
**Solutions:**
1. Change `CAMERA_INDEX` in config.py (try 0, 1, 2)
2. Close other programs using camera
3. Try: `python test_camera.py`
4. On Linux, check permissions: `sudo usermod -a -G video $USER`

### Problem: Low FPS (< 10)
**Solutions:**
1. Reduce resolution in config.py:
   ```python
   FRAME_WIDTH = 320
   FRAME_HEIGHT = 240
   ```
2. Use smaller YOLO model (already using yolov8n - smallest)
3. Disable visualization:
   ```python
   SHOW_DETECTIONS = False
   SHOW_TRACKS = False
   ```

### Problem: No detections
**Solutions:**
1. Lower confidence threshold in config.py:
   ```python
   CONFIDENCE_THRESHOLD = 0.3
   ```
2. Improve lighting
3. Make sure objects are in frame
4. Try detecting common objects (person, phone, cup)

### Problem: ESP32 won't connect
**Solutions:**
1. Check COM port is correct
2. Install drivers:
   - CP210x: https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers
   - CH340: http://www.wch-ic.com/downloads/CH341SER_ZIP.html
3. Wait 2 seconds after connection for ESP32 boot
4. Try different USB cable/port
5. Check ESP32 is powered on (LED should be lit)

### Problem: Servos jitter or don't move
**Solutions:**
1. Check servo connections (pins 18, 19)
2. Use external power for servos (not ESP32 5V pin)
3. Increase smoothing in config.py:
   ```python
   SMOOTHING_FACTOR = 0.5
   ```
4. Add capacitor across servo power supply

---

## Performance Benchmarks

### Good Performance
- FPS: 25-30
- Detection latency: < 50ms
- Tracking accuracy: 95%+
- Servo response: < 100ms

### Acceptable Performance
- FPS: 15-25
- Detection latency: 50-100ms
- Tracking accuracy: 80%+
- Servo response: 100-200ms

### Poor Performance (Need Optimization)
- FPS: < 15
- Detection latency: > 100ms
- Tracking accuracy: < 80%
- Servo response: > 200ms

---

## Test Data Recording

### Record Test Session
1. Enable logging in config.py:
   ```python
   LOG_TO_FILE = True
   ```
2. Run system
3. Check `turret_log.txt` for events

### Log Format
```
[2025-10-27 14:30:45] System started
[2025-10-27 14:30:47] ESP32 connection established
[2025-10-27 14:30:50] System ARMED
[2025-10-27 14:31:05] FIRED at yaw=15.3, pitch=25.7
```

---

## Quick Test Checklist

Before showing to your team:

- [ ] test_camera.py runs successfully
- [ ] test_system.py passes all tests
- [ ] main.py opens camera feed
- [ ] Objects are detected and boxed
- [ ] Moving objects show trails
- [ ] Target selection works (red crosshair)
- [ ] Angles displayed make sense
- [ ] All keyboard controls work
- [ ] FPS is acceptable (>15)
- [ ] No error messages in terminal

With ESP32 connected:
- [ ] Serial port configured correctly
- [ ] ESP32 connects (no error message)
- [ ] Servos respond to object movement
- [ ] Emergency stop works
- [ ] Arm/disarm works
- [ ] Manual fire works

---

## Next Steps After Testing

1. **Calibration:**
   - Measure actual camera FOV
   - Adjust servo angle limits
   - Tune threat weights
   - Test at various distances

2. **Optimization:**
   - Tune smoothing factor
   - Adjust detection threshold
   - Configure no-fire zones
   - Test auto-fire (if needed)

3. **Documentation:**
   - Record test results
   - Document any issues found
   - Note calibration values
   - Create user manual

4. **Field Testing:**
   - Test with actual targets
   - Verify safety features
   - Test in various conditions
   - Document performance

---

## Summary

**Minimum Testing Path:**
```bash
1. pip install opencv-python ultralytics pyserial numpy
2. python test_camera.py          # Verify camera works
3. python test_system.py          # Verify all modules work
4. python main.py                 # Run full system
5. Test with ESP32 (if available)
```

**Expected Time:**
- Installation: 5-10 minutes
- Camera test: 1 minute
- System test: 1 minute
- Full system test: 5-10 minutes
- ESP32 integration: 15-30 minutes

**Good luck with testing! 🚀**
