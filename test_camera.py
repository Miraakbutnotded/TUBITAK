"""
Simple camera test script
Tests if camera is working and displays the feed
"""

import cv2
import config

print("Camera Test Script")
print("=" * 60)
print("This will test if your camera is working properly.")
print("Press 'q' to quit")
print("=" * 60)

# Try to open camera
cap = cv2.VideoCapture(config.CAMERA_INDEX)

if not cap.isOpened():
    print("\nERROR: Could not open camera!")
    print("\nTroubleshooting:")
    print("1. Check if camera is connected")
    print("2. Try different CAMERA_INDEX values in config.py (0, 1, 2...)")
    print("3. Check if another program is using the camera")
    exit(1)

# Set camera properties
cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
cap.set(cv2.CAP_PROP_FPS, config.FPS)

# Get actual properties
actual_width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
actual_height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
actual_fps = cap.get(cv2.CAP_PROP_FPS)

print(f"\n✓ Camera opened successfully!")
print(f"Resolution: {int(actual_width)}x{int(actual_height)}")
print(f"FPS: {int(actual_fps)}")
print("\nDisplaying camera feed... Press 'q' to quit\n")

frame_count = 0
import time
start_time = time.time()

while True:
    ret, frame = cap.read()
    
    if not ret:
        print("ERROR: Failed to read frame")
        break
    
    frame_count += 1
    
    # Calculate FPS
    elapsed = time.time() - start_time
    if elapsed > 0:
        fps = frame_count / elapsed
    else:
        fps = 0
    
    # Draw info on frame
    cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.putText(frame, "Press 'q' to quit", (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    # Draw crosshair at center
    h, w = frame.shape[:2]
    center_x, center_y = w // 2, h // 2
    cv2.line(frame, (center_x - 20, center_y), (center_x + 20, center_y), (0, 255, 0), 2)
    cv2.line(frame, (center_x, center_y - 20), (center_x, center_y + 20), (0, 255, 0), 2)
    cv2.circle(frame, (center_x, center_y), 5, (0, 255, 0), -1)
    
    cv2.imshow("Camera Test", frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

print("\n✓ Camera test completed successfully!")
print(f"Average FPS: {fps:.1f}")
