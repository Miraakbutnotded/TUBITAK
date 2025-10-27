"""
Object Detection Module - STEP 2
Handles real-time detection of aerial targets using YOLO
"""

import cv2
from ultralytics import YOLO
import config


class ObjectDetector:
    """
    Detects aerial objects (drones, balloons, aircraft) in video frames
    """
    
    def __init__(self, model_path='yolov8n.pt', confidence_threshold=0.5):
        """
        Initialize the object detector
        
        Args:
            model_path: Path to YOLO model file
            confidence_threshold: Minimum confidence for valid detection
        """
        print("Loading model...")
        self.model = YOLO(model_path)
        self.confidence_threshold = confidence_threshold
        self.target_classes = config.TARGET_CLASSES if hasattr(config, 'TARGET_CLASSES') else []
        print("model loaded")
        if self.target_classes:
            print(f"Filtering for classes: {self.target_classes}")
        else:
            print("Detecting all object classes")
    
    def detect(self, frame):
        """
        Detect objects in a single frame
        
        Args:
            frame: OpenCV image (numpy array)
            
        Returns:
            list of detections, each containing:
                - bbox: (x1, y1, x2, y2) bounding box coordinates
                - confidence: detection confidence score
                - class_id: object class ID
                - class_name: object class name
        """
        # TODO: Run YOLO inference on frame
        # TODO: Filter by confidence threshold
        # TODO: Extract bounding boxes, classes, and scores
        # TODO: Return formatted detection list

        #Run YOLO inference
        results = self.model(frame, verbose = False)

        detections = []

        #Extract detection information
        for result in results:
            boxes = result.boxes
            for box in boxes:
                #Get Confidence Score
                confidence = float(box.conf[0])

                # Filter by confidence threshold
                if confidence >= self.confidence_threshold:
                    #Get Bounding Box coordinates
                    x1, y1, x2, y2 = map(int, box.xyxy[0])

                    #Get Class ID and Name
                    class_id = int(box.cls[0])
                    class_name = self.model.names[class_id]
                    
                    # Filter by target classes (if specified)
                    if self.target_classes and class_name not in self.target_classes:
                        continue

                    # Create detection dictionary
                    detection = {
                        'bbox' : (x1, y1, x2, y2),
                        'confidence' : confidence,
                        'class_id' : class_id,
                        'class_name' : class_name
                    }

                    detections.append(detection)

        return detections
    
    def draw_detections(self, frame, detections):
        """
        Draw bounding boxes and labels on frame
        
        Args:
            frame: OpenCV image
            detections: List of detections from detect()
            
        Returns:
            Annotated frame with bounding boxes
        """
        # TODO: Draw rectangle for each detection
        # TODO: Add label text with class name and confidence
        # TODO: Return annotated frame

        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            confidence = det['confidence']
            class_name = det['class_name']  

            #draw bounding box
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

            #Create label text
            label = f"{class_name}: {confidence:.2f}"

            #Get text size for back ground rectangel
            (text_width, text_height), baseline = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)

            #Draw background rectangle for text
            cv2.rectangle(frame, (x1, y1 - text_height - baseline), (x1 + text_width, y1), (0, 255, 0), -1)

            #Put label text on top
            cv2.putText(frame, label, (x1, y1 - baseline), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        return frame
