# Air Defense Turret System

AI-powered turret system that detects, tracks, and targets objects using YOLOv8 and ESP32 hardware.

## Installation

```bash
git clone https://github.com/Miraakbutnotded/TUBITAK.git
cd TUBITAK
pip install -r requirements.txt
```

## Usage

```bash
# Test camera
python test_camera.py

# Test all components
python test_system.py

# Run full system
python main.py
```

## Configuration

Edit `config.py` to adjust:
- Camera settings (CAMERA_INDEX, resolution)
- Detection thresholds
- Serial port for ESP32
- Target classes

## Project Structure

```
TUBITAK/
├── main.py                 # Main entry point
├── detector.py             # YOLO object detection
├── tracker.py              # Multi-object tracking
├── threat_analyzer.py      # Target prioritization
├── aiming.py               # Aiming calculations
├── turret_controller.py    # ESP32 hardware control
├── config.py               # Configuration
├── utils.py                # Helper functions
└── requirements.txt        # Dependencies
```

## Technologies

- Python 3.11
- YOLOv8 (Ultralytics)
- OpenCV
- ESP32 (115200 baud)
- PySerial
- NumPy

## License

Educational project for TUBITAK competition.

- Try baud rate 115200 (ESP32 standard)

**Low FPS:**
- Reduce frame resolution
- Use smaller YOLO model (yolov8n instead of yolov8m)
- Disable visualization during operation

**Poor detection:**
- Adjust CONFIDENCE_THRESHOLD
- Train custom YOLO model
- Improve lighting conditions
