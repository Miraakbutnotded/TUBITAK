# Testing Flowchart

This guide shows the exact order to test the system after cloning.

```
START: Just Cloned the Repo
           |
           v
┌──────────────────────────┐
│ 1. Install Dependencies  │
│   pip install -r         │
│   requirements.txt       │
└──────────┬───────────────┘
           │
           v
┌──────────────────────────┐
│ 2. Run test_system.py    │
│   Tests all components   │
└──────────┬───────────────┘
           │
      ┌────┴────┐
      │ PASS?   │
      └────┬────┘
           │
    ┌──────┴───────┐
    │              │
   YES            NO
    │              │
    v              v
┌───────────┐  ┌─────────────────────┐
│ Continue  │  │ Check error message │
│ to Step 3 │  │ - Missing packages? │
└─────┬─────┘  │   pip install ...   │
      │        │ - Python version?   │
      │        │   Need 3.8+         │
      │        └─────────────────────┘
      v                  │
┌──────────────────────┐ │
│ 3. Run               │ │
│ test_camera.py       │ │
│ Test camera access   │ │
└──────────┬───────────┘ │
           │             │
      ┌────┴────┐        │
      │ PASS?   │        │
      └────┬────┘        │
           │             │
    ┌──────┴───────┐    │
    │              │    │
   YES            NO    │
    │              │    │
    v              v    │
┌───────────┐  ┌──────────────────┐
│ Continue  │  │ Camera not found │
│ to Step 4 │  │ Edit config.py:  │
└─────┬─────┘  │ CAMERA_INDEX = 1 │
      │        │ or 2 or 3        │
      │        └──────────────────┘
      v                  │
┌──────────────────────┐ │
│ 4. Run               │ │
│ test_detector.py     │ │
│ Test YOLO detection  │ │
└──────────┬───────────┘ │
           │             │
      ┌────┴────┐        │
      │ PASS?   │        │
      └────┬────┘        │
           │             │
    ┌──────┴───────┐    │
    │              │    │
   YES            NO    │
    │              │    │
    v              v    │
┌───────────┐  ┌──────────────────────┐
│ Continue  │  │ No detections?       │
│ to Step 5 │  │ - Improve lighting   │
└─────┬─────┘  │ - Hold object close  │
      │        │ - Lower threshold in │
      │        │   config.py (0.3)    │
      │        └──────────────────────┘
      v                  │
┌──────────────────────┐ │
│ 5. Run main.py       │ │
│ Full system test     │ │
└──────────┬───────────┘ │
           │             │
      ┌────┴────┐        │
      │ PASS?   │        │
      └────┬────┘        │
           │             │
    ┌──────┴───────┐    │
    │              │    │
   YES            NO    │
    │              │    │
    v              v    │
┌───────────┐  ┌──────────────────────┐
│ SUCCESS!  │  │ Error messages?      │
│ System    │  │ - Check terminal     │
│ working   │  │ - Read error logs    │
│ fully     │  │ - See troubleshoot   │
└─────┬─────┘  │   section in README  │
      │        └──────────┬───────────┘
      v                   │
┌──────────────────────┐  │
│ 6. (Optional)        │  │
│ Connect ESP32        │  │
│ See ESP32_SETUP.md   │  │
└──────────────────────┘  │
      │                   │
      v                   │
┌──────────────────────┐  │
│ COMPLETE SYSTEM      │  │
│ Hardware + Software  │  │
└──────────────────────┘  │
      │                   │
      v                   v
┌──────────────────────────────┐
│ Ready for Competition!       │
└──────────────────────────────┘
```

## Quick Decision Tree

**Question: "Does my camera work?"**
→ Run `test_camera.py`
  - See video? YES Camera works
  - Black screen? NO Change CAMERA_INDEX in config.py

**Question: "Are all components installed?"**
→ Run `test_system.py`
  - 6 green checkmarks? YES Everything installed
  - Red X marks? NO Check error message, reinstall packages

**Question: "Is YOLO detecting objects?"**
→ Run `test_detector.py`
  - Boxes around objects? YES Detection works
  - No boxes? NO Hold object closer, improve lighting

**Question: "Does the full system work?"**
→ Run `main.py`
  - See tracked objects with trails? YES System works
  - Crashes or errors? NO Check terminal for error message

**Question: "Do I need ESP32 to test?"**
→ NO! System runs in simulation mode without hardware

## Testing Checklist

Copy this checklist and mark as you go:

```
□ Cloned repository
□ Installed Python 3.8+ 
□ Ran: pip install -r requirements.txt
□ Ran: python test_system.py → All ✓
□ Ran: python test_camera.py → Saw video
□ Ran: python test_detector.py → Saw bounding boxes
□ Ran: python main.py → Saw tracking and targeting
□ Tested keyboard controls (q, e, f, a, d)
□ (Optional) Connected ESP32 hardware
□ (Optional) Uploaded Arduino code to ESP32
□ (Optional) Tested servo movement
```

## Time Estimates

| Test | Time | Complexity |
|------|------|------------|
| Install dependencies | 2-3 min | Easy |
| test_system.py | 10 sec | Easy |
| test_camera.py | 30 sec | Easy |
| test_detector.py | 1 min | Easy |
| main.py (software only) | 2 min | Easy |
| ESP32 setup | 10-15 min | Medium |
| Full hardware test | 5 min | Medium |
| **Total (software only)** | **~6 minutes** | **Easy** |
| **Total (with hardware)** | **~25 minutes** | **Medium** |

## Expected Results at Each Stage

### After `pip install`
```
Successfully installed:
- opencv-python
- ultralytics
- pyserial
- numpy
- torch
```

### After `test_system.py`
```
✓ Detector initialized
✓ Tracker initialized  
✓ Threat Analyzer initialized
✓ Aiming System initialized
✓ Turret Controller initialized
✓ Utils functions working
All tests passed! ✓
```

### After `test_camera.py`
```
[Window shows live camera feed]
FPS: 30.5
Press 'q' to quit
```

### After `test_detector.py`
```
[Window shows camera with bounding boxes]
Detected: person (0.89)
Detected: cell phone (0.76)
FPS: 25.3
```

### After `main.py`
```
[Window shows full system]
Mode: SIMULATION
Target: person (ID: 3)
Threat: 0.87
Yaw: 5.2° | Pitch: -2.1°
FPS: 22.8
```

## When to Read Full Documentation

- **Before hardware connection:** Read `ESP32_SETUP.md`
- **If balloon detection fails:** Read `BALLOON_DETECTION.md`
- **For detailed testing:** Read `TESTING_GUIDE.md`
- **For technical details:** Read `IMPLEMENTATION_SUMMARY.md`
- **For troubleshooting:** Read `README.md` troubleshooting section

## Common Issues Quick Reference

| Issue | Quick Fix | Details |
|-------|-----------|---------|
| No camera | Change CAMERA_INDEX | Try 0, 1, 2 in config.py |
| Module not found | Reinstall packages | `pip install -r requirements.txt` |
| Low FPS | Lower resolution | FRAME_WIDTH=640 in config.py |
| No detections | Better lighting | Move closer, brighter room |
| Serial port error | Update port name | Check Device Manager (Windows) |
| Black screen | Wrong camera index | Try all values 0-3 |

---

**Bottom Line:** If `test_system.py` passes, the system works! Everything else is just seeing it in action.
