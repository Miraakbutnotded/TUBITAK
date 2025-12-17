"""
Test Script for object detector.
"""

from detector import ObjectDetector
import cv2
import config

def main():
    #Initialize detector with config settings
    detector = ObjectDetector(model_path=config.YOLO_MODEL_PATH, confidence_threshold=config.CONFIDENCE_THRESHOLD)

    # Start camera

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Could not open camera.")
        return

    print("Testing detector... Press Ctrl+C to stop")
    print("Showing ALL detections (no filtering)")
    
    frame_count = 0
    while frame_count < 100:  # Test 100 frames
        #Read frame

        ret, frame = cap.read()
        if not ret:
            print("Error could not read frame")
            break

        #Detect objects
        detections = detector.detect(frame)

        if frame_count % 10 == 0:  # Print every 10 frames
            print(f"Frame {frame_count}: {len(detections)} detection(s)")
            
        if len(detections) > 0:
            print(f"  FOUND: {len(detections)} object(s)!")
            for det in detections:
                print(f"  - {det['class_name']}: {det['confidence']:.2f}")
        
        #draw detections
        frame = detector.draw_detections(frame, detections)

        #Display detection count
        cv2.putText(frame,
                    f"Detections: {len(detections)}",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2)

        # Save frame with detections
        if len(detections) > 0:
            cv2.imwrite(f"detection_test_{frame_count}.jpg", frame)
            print(f"  Saved: detection_test_{frame_count}.jpg")
        
        # Show window
        cv2.imshow('Balloon Detection Test', frame)
        
        # Press 'q' to quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        
        frame_count += 1

    #Cleanup
    cap.release()
    cv2.destroyAllWindows()
    print(f"\n✓ Test complete! Captured {frame_count} frames")
    if frame_count > 0:
        print("Check detection_test_*.jpg files for results")
    else:
        print("No detections found - model may need retraining")

if __name__ == "__main__":
    main()