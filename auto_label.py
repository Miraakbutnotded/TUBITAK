"""
Auto-label balloon images using YOLOv8
"""
from ultralytics import YOLO
import os
from pathlib import Path

print("Loading YOLO model...")
model = YOLO('yolov8n.pt')

# Get all images from dataset folder
image_folder = Path('dataset')
images = list(image_folder.glob('*.jpg')) + list(image_folder.glob('*.png')) + list(image_folder.glob('*.jpeg'))

print(f"Found {len(images)} images")

if len(images) == 0:
    print("No images found in dataset folder!")
    exit(1)

# Create labels folder
labels_folder = image_folder / 'labels'
labels_folder.mkdir(exist_ok=True)

print("\nAuto-labeling images...")
labeled_count = 0

for img_path in images:
    # Run detection
    results = model(str(img_path), verbose=False)
    
    # Save labels in YOLO format (class x_center y_center width height)
    label_path = labels_folder / f"{img_path.stem}.txt"
    
    with open(label_path, 'w') as f:
        for box in results[0].boxes:
            # Get normalized coordinates
            x_center, y_center, width, height = box.xywhn[0].tolist()
            
            # Class 0 for balloon (single class dataset)
            f.write(f"0 {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")
    
    labeled_count += 1
    if labeled_count % 10 == 0:
        print(f"Labeled {labeled_count}/{len(images)} images...")

print(f"\n✓ Successfully labeled {labeled_count} images!")
print(f"Labels saved to: {labels_folder}")
print("\nNext step: Run training script")
