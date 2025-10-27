"""
Test Script for object detector.
"""

from detector import ObjectDetector
import cv2

def main():
    #Inıtıalize detector
    detector = ObjectDetector(model_path= "yolo8n.pt", confidence_threshold=0.5)

    # Start camera

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Could not open camera.")
        return

    print("Press Q to quit")
    
    while true:
        #Read frame

        ret, frame = cap.read()
        if not ret:
            print("Error could not read frame")
            break

        #Detect objects
        detections = detector.detect(frame)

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

        #Show Frame
        cv2.imshow("Detector Test", frame)

        #Check for quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    #Cleanup
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()