# Quick Test Guide - 5 Minutes

This is a rapid test guide for someone who just cloned the repository.

## Prerequisites

- Python 3.8+ installed
- Webcam connected
- 5 minutes of time

## 60-Second Test

```bash
# 1. Clone and enter directory
git clone https://github.com/Miraakbutnotded/TUBITAK.git
cd TUBITAK

# 2. Install packages (takes 1-2 minutes)
pip install opencv-python ultralytics pyserial numpy

# 3. Run test (takes 10 seconds)
python test_system.py
```

**[YES] Expected Output:**
```
Testing Air Defense Turret System Components
============================================

✓ Detector initialized
✓ Tracker initialized
✓ Threat Analyzer initialized
✓ Aiming System initialized
✓ Turret Controller initialized (simulation mode)
✓ Utils functions working

All tests passed! ✓
```

If you see this, **the system works!**

## 2-Minute Camera Test

```bash
# Test with live camera
python test_camera.py
```

**[YES] Expected:** Window opens showing your webcam feed with FPS counter  
**[NO] If black screen:** Edit `config.py`, change `CAMERA_INDEX = 0` to `1` or `2`

Press `q` to quit.

## 5-Minute Full Test

```bash
# Run complete system
python main.py
```

**[YES] Expected:**
- Camera feed with bounding boxes around objects
- Green trails behind moving objects
- Red crosshair on highest priority target
- Angle calculations shown on screen

**Try this:**
1. Move an object (phone, cup, etc.) in front of camera
2. System should detect it and draw a box around it
3. Move it around - system should track it with a green trail
4. Move multiple objects - system selects highest priority target (red crosshair)

**Controls:**
- Press `q` to quit
- Press `e` for emergency stop
- Press `f` to fire (if armed and target locked)
- Press `a` to arm/disarm

## Troubleshooting (1 minute fixes)

### No camera image
```python
# Edit config.py, line ~15
CAMERA_INDEX = 1  # Try 1, then 2, then 3
```

### "Module not found" error
```bash
# Reinstall packages
pip install --upgrade opencv-python ultralytics pyserial numpy
```

### Camera works but no detections
- Wave your hand in front of camera
- Hold up a phone, cup, or other object
- Ensure good lighting (not too dark)

### Low FPS (below 15)
```python
# Edit config.py
FRAME_WIDTH = 640   # Lower resolution
FRAME_HEIGHT = 480
```

## What Next?

1. **Read full documentation:** `README.md`
2. **Hardware setup:** `ESP32_SETUP.md` (if you have ESP32)
3. **Detect balloons:** `BALLOON_DETECTION.md`
4. **Detailed testing:** `TESTING_GUIDE.md`

## Quick FAQ

**Q: Do I need the ESP32 hardware to test?**  
A: No! System runs in simulation mode without hardware.

**Q: Why aren't balloons being detected?**  
A: YOLO doesn't have a "balloon" class. See `BALLOON_DETECTION.md` for solutions.

**Q: Can I test on laptop camera?**  
A: Yes! Just make sure `CAMERA_INDEX = 0` in config.py.

**Q: How do I know if it's working?**  
A: If `test_system.py` shows all green checkmarks ✓, it's working!

**Q: What Python version do I need?**  
A: Python 3.8 or higher (3.11 recommended).

## Expected File Structure After Testing

```
TUBITAK/
├── main.py                    # ✓ Working
├── test_system.py             # ✓ Passed all tests
├── test_camera.py             # ✓ Shows camera feed
├── config.py                  # ✓ Configuration
├── detector.py                # ✓ YOLO detection
├── tracker.py                 # ✓ Object tracking
├── threat_analyzer.py         # ✓ Target selection
├── aiming.py                  # ✓ Angle calculation
├── turret_controller.py       # ✓ Hardware control (simulation mode)
├── utils.py                   # ✓ Helper functions
├── yolov8n.pt                 # ✓ Downloaded automatically (~6MB)
└── requirements.txt           # ✓ Dependencies installed
```

## Success Criteria

[YES] **Basic Success:** All tests pass in `test_system.py`  
[YES] **Camera Success:** `test_camera.py` shows live video  
[YES] **Detection Success:** `main.py` draws boxes around objects  
[YES] **Tracking Success:** `main.py` shows trails behind moving objects  
[YES] **Targeting Success:** `main.py` puts red crosshair on priority target  

If you achieve all 5, the system is **fully functional** without hardware!

---

**Time Investment:**
- Installation: 2 minutes
- Basic test: 30 seconds
- Camera test: 1 minute
- Full test: 2 minutes
- **Total: ~5 minutes**
