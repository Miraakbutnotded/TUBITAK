# Air Defense Turret System - AI Component

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Download YOLO model (will download automatically on first run)
# Or manually download from: https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt

# 3. Configure settings (optional)
# Edit config.py to adjust camera, detection, and hardware settings

# 4. Test the system
python test_system.py

# 5. Run the main program
python main.py
```

**⚠️ Note:** Hardware connection is optional. The system will run in simulation mode if ESP32 is not connected.

## Project Structure

```
TUBITAK/
├── main.py                 # Main entry point - integrates all modules
├── detector.py             # STEP 2: Object detection with YOLO
├── tracker.py              # STEP 3: Target tracking and prediction
├── threat_analyzer.py      # STEP 4: Threat prioritization
├── aiming.py               # STEP 5: Aiming calculations
├── turret_controller.py    # STEP 6: Hardware communication
├── config.py               # Configuration settings
├── utils.py                # Helper functions
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Implementation Status

Follow these steps in order:

### ✅ STEP 1: Environment Setup
- [x] Create virtual environment
- [x] Install dependencies: `pip install -r requirements.txt`
- [ ] Test camera: Run simple OpenCV camera test

### ✅ STEP 2: Object Detection (`detector.py`)
**Status: COMPLETE**
- [x] Load YOLO model in `__init__`
- [x] Run inference in `detect()` method
- [x] Filter detections by confidence
- [x] Format output as list of dictionaries
- [x] Draw bounding boxes in `draw_detections()`

**Test:** Display camera feed with bounding boxes around detected objects

### ✅ STEP 3: Target Tracking (`tracker.py`)
**Status: COMPLETE**
- [x] Create data structures for storing tracks
- [x] Match detections to existing tracks (distance-based)
- [x] Update position history
- [x] Calculate velocity from position changes
- [x] Predict future position using linear extrapolation

**Test:** Track a moving object and display its trail

### ✅ STEP 4: Threat Analysis (`threat_analyzer.py`)
**Status: COMPLETE**
- [x] Calculate distance score (closer = higher)
- [x] Calculate speed score (faster = higher)
- [x] Apply type-based priorities
- [x] Combine into total threat score
- [x] Select highest priority target

**Test:** Move multiple objects and verify correct target selection

### ✅ STEP 5: Aiming System (`aiming.py`)
**Status: COMPLETE**
- [x] Convert pixel coordinates to angles using FOV
- [x] Calculate lead angle based on velocity
- [x] Apply angle smoothing
- [x] Constrain angles to servo limits
- [x] Gravity compensation

**Test:** Print calculated angles, verify they change correctly with target movement

### ✅ STEP 6: Hardware Integration (`turret_controller.py`)
**Status: COMPLETE**
- [x] Open serial connection to ESP32
- [x] Format angle commands
- [x] Send commands to ESP32
- [x] Implement fire command
- [x] Add safety checks and emergency stop
- [ ] Optional: Implement WiFi communication

**ESP32 Notes:**
- Uses higher baud rate (115200 vs Arduino's 9600)
- Boot time is ~1-2 seconds (wait for initialization)
- Port typically /dev/ttyUSB0 on Linux (not ttyACM0)
- Supports WiFi/Bluetooth for wireless control

**Test:** Connect to hardware, verify servos move to commanded angles

### ✅ STEP 7: Main Integration (`main.py`)
**Status: COMPLETE**
- [x] Initialize all modules
- [x] Start camera capture
- [x] Run main loop: detect → track → analyze → aim → fire
- [x] Handle keyboard input (manual fire, emergency stop, quit)
- [x] Display visualization
- [x] Clean shutdown

**Test:** Full system test with all components

### 🧪 STEP 8: Testing & Calibration
- [ ] Test with various targets
- [ ] Calibrate FOV and servo angles
- [ ] Tune threat weights
- [ ] Add logging for analysis
- [x] Implement safety features

## Configuration

Edit `config.py` to adjust:
- Camera settings
- Detection thresholds
- Servo angle limits
- Serial port
- Safety settings

## Running the System

```bash
# Activate virtual environment
source venv/bin/activate

# Run main program
python main.py
```

## Keyboard Controls (to implement in main.py)
- `q`: Quit
- `e`: Emergency stop
- `f`: Manual fire (when target locked)
- `a`: Arm/disarm system
- `d`: Toggle debug visualization

## ESP32 Communication Protocol

**Serial Communication (Default):**
- Baud Rate: 115200
- Port: COM3 (Windows) or /dev/ttyUSB0 (Linux)

Expected format for servo commands:
```
YAW:90,PITCH:45\n
```

Expected format for fire command:
```
FIRE\n
```

ESP32 should respond with:
```
OK\n
```

**WiFi Communication (Optional):**
- ESP32 can host a WiFi access point or connect to existing network
- Send HTTP requests or use WebSocket for real-time control
- Useful for wireless operation and monitoring

## Safety Checklist

- [ ] Emergency stop function works
- [ ] Servo angle limits enforced
- [ ] No-fire zones configured
- [ ] Manual override available
- [ ] System disarms on error
- [ ] Physical safety features in place

## Next Steps After Completion

1. **Custom Training:** Train YOLO on specific drone/balloon dataset
2. **Depth Estimation:** Add stereo camera or LiDAR for accurate distance
3. **Multi-threading:** Separate detection, tracking, and control threads
4. **Advanced Prediction:** Use Kalman filter for better tracking
5. **Hit Confirmation:** Add feedback system to verify hits

## Troubleshooting

**Camera not opening:**
- Check CAMERA_INDEX in config.py
- Try different indices (0, 1, 2...)

**Serial connection failed:**
- Verify correct port in config.py
- Check ESP32 is connected and code uploaded
- ESP32 takes 1-2 seconds to boot - add delay after connection
- Windows: Install CP210x or CH340 USB drivers if needed
- Linux: Add user to dialout group (`sudo usermod -a -G dialout $USER`)
- Try baud rate 115200 (ESP32 standard)

**Low FPS:**
- Reduce frame resolution
- Use smaller YOLO model (yolov8n instead of yolov8m)
- Disable visualization during operation

**Poor detection:**
- Adjust CONFIDENCE_THRESHOLD
- Train custom YOLO model
- Improve lighting conditions
