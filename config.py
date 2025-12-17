"""
Configuration file for Air Defense Turret System
Centralized settings for all modules
"""

# ==================== CAMERA SETTINGS ====================
CAMERA_INDEX = 0  # 0 for default camera, or video file path
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
FPS = 30

# ==================== DETECTION SETTINGS ====================
YOLO_MODEL_PATH = 'color_balloon_model.pt'  # Path to custom blue/red balloon model
CONFIDENCE_THRESHOLD = 0.3  # Minimum confidence for valid detection (lower for red balloons)
# Separate blue and red balloons for color-based threat prioritization
TARGET_CLASSES = ['blue_balloon', 'red_balloon']  # Detect by color
# Or specify: ['drone', 'bird', 'airplane', 'kite', 'sports ball', 'frisbee', 'person']

# ==================== TRACKING SETTINGS ====================
MAX_TRACK_HISTORY = 30  # Number of positions to store per track
MAX_MATCH_DISTANCE = 100  # Maximum pixels for matching detection to track
TRACK_TIMEOUT = 15  # Frames before removing inactive track
PREDICTION_FRAMES = 5  # Frames ahead to predict

# ==================== THREAT ANALYSIS SETTINGS ====================
THREAT_WEIGHTS = {
    'distance': 0.4,  # Weight for distance factor
    'speed': 0.3,     # Weight for speed factor
    'type': 0.3       # Weight for object type
}

TYPE_PRIORITIES = {
    'drone': 100,
    'airplane': 80,
    'helicopter': 90,
    'kite': 40,
    'bird': 10,
    'balloon': 30
}

# ==================== AIMING SETTINGS ====================
HORIZONTAL_FOV = 60  # Horizontal field of view in degrees
VERTICAL_FOV = 45    # Vertical field of view in degrees

# Servo angle limits
YAW_MIN = -90
YAW_MAX = 90
PITCH_MIN = -20
PITCH_MAX = 80

# Lead calculation
PROJECTILE_SPEED = 50  # m/s (adjust based on your firing mechanism)
GRAVITY = 9.81  # m/s²

# Angle smoothing
SMOOTHING_FACTOR = 0.3  # 0 = no smoothing, 1 = maximum smoothing

# ==================== TURRET HARDWARE SETTINGS ====================
# ESP32 Configuration
SERIAL_PORT = 'COM3'  # Change to '/dev/ttyUSB0' for Linux (ESP32 typically uses ttyUSB)
BAUDRATE = 115200  # ESP32 standard baud rate (higher than Arduino's 9600)
SERIAL_TIMEOUT = 1

# Communication Protocol
# ESP32 supports both Serial (USB) and WiFi/Bluetooth communication
USE_WIFI = False  # Set to True to use WiFi instead of serial
ESP32_IP = '192.168.4.1'  # ESP32 IP address (if using WiFi)
ESP32_PORT = 80  # Port for WiFi communication

# Lock-on threshold
LOCK_THRESHOLD_DEGREES = 2.0  # Fire when within this angle of target

# ==================== SAFETY SETTINGS ====================
AUTO_FIRE_ENABLED = False  # Set to True to enable automatic firing
MANUAL_OVERRIDE_KEY = 'f'  # Keyboard key for manual fire
EMERGENCY_STOP_KEY = 'e'   # Keyboard key for emergency stop

# No-fire zones (list of rectangles: [(x1, y1, x2, y2), ...])
NO_FIRE_ZONES = [
    # Example: (0, 0, 100, 100)  # Top-left corner
]

# ==================== DEBUG SETTINGS ====================
SHOW_DETECTIONS = True  # Draw bounding boxes
SHOW_TRACKS = True      # Draw track trails
SHOW_PREDICTIONS = True # Draw predicted positions
SHOW_CROSSHAIR = True   # Draw aiming crosshair
VERBOSE = True          # Print debug information
LOG_TO_FILE = True      # Save logs to file
LOG_FILE = 'turret_log.txt'
