"""
Convert labelme JSON labels to YOLO format and organize dataset for training
"""
import json
import os
from pathlib import Path
import shutil
import random

# Paths
DATASET_DIR = Path(__file__).parent / 'raw_images'  # Put new images here for labeling
LABELED_DIR = DATASET_DIR / 'labeled_dataset'
OUTPUT_DIR = Path(__file__).parent / 'balloon_training'

# Class mapping (matching your labelme labels - note the spelling)
CLASS_MAP = {
    'Blue Baloon': 0,
    'Red Baloon': 1,
    'blue_balloon': 0,  # Fallback
    'red_balloon': 1    # Fallback
}

def convert_labelme_to_yolo(json_path, img_width, img_height):
    """Convert labelme JSON annotation to YOLO format"""
    with open(json_path, 'r') as f:
        data = json.load(f)
    
    yolo_lines = []
    for shape in data['shapes']:
        label = shape['label']
        if label not in CLASS_MAP:
            print(f"Warning: Unknown label '{label}' in {json_path}")
            continue
        
        class_id = CLASS_MAP[label]
        points = shape['points']
        
        # Get bounding box from polygon points
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        x_min, x_max = min(xs), max(xs)
        y_min, y_max = min(ys), max(ys)
        
        # Convert to YOLO format (normalized center x, center y, width, height)
        x_center = ((x_min + x_max) / 2) / img_width
        y_center = ((y_min + y_max) / 2) / img_height
        width = (x_max - x_min) / img_width
        height = (y_max - y_min) / img_height
        
        yolo_lines.append(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}")
    
    return yolo_lines

def main():
    # Create output directories
    train_img_dir = OUTPUT_DIR / 'images' / 'train'
    val_img_dir = OUTPUT_DIR / 'images' / 'val'
    train_label_dir = OUTPUT_DIR / 'labels' / 'train'
    val_label_dir = OUTPUT_DIR / 'labels' / 'val'
    
    for d in [train_img_dir, val_img_dir, train_label_dir, val_label_dir]:
        d.mkdir(parents=True, exist_ok=True)
    
    # Get all JSON files
    json_files = list(LABELED_DIR.glob('*.json'))
    print(f"Found {len(json_files)} labeled images")
    
    if len(json_files) == 0:
        print("Error: No JSON files found in labeled_dataset folder!")
        return
    
    # Shuffle and split 80/20
    random.seed(42)
    random.shuffle(json_files)
    split_idx = int(len(json_files) * 0.8)
    train_files = json_files[:split_idx]
    val_files = json_files[split_idx:]
    
    print(f"Training set: {len(train_files)} images")
    print(f"Validation set: {len(val_files)} images")
    
    # Process training set
    for json_path in train_files:
        # Get corresponding image
        img_name = json_path.stem + '.jpg'
        img_path = DATASET_DIR / img_name
        
        if not img_path.exists():
            print(f"Warning: Image not found: {img_path}")
            continue
        
        # Get image dimensions
        from PIL import Image
        with Image.open(img_path) as img:
            img_width, img_height = img.size
        
        # Convert labels
        yolo_lines = convert_labelme_to_yolo(json_path, img_width, img_height)
        
        if not yolo_lines:
            print(f"Warning: No valid labels in {json_path}")
            continue
        
        # Copy image and save label
        shutil.copy(img_path, train_img_dir / img_name)
        label_path = train_label_dir / (json_path.stem + '.txt')
        label_path.write_text('\n'.join(yolo_lines))
    
    # Process validation set
    for json_path in val_files:
        img_name = json_path.stem + '.jpg'
        img_path = DATASET_DIR / img_name
        
        if not img_path.exists():
            print(f"Warning: Image not found: {img_path}")
            continue
        
        from PIL import Image
        with Image.open(img_path) as img:
            img_width, img_height = img.size
        
        yolo_lines = convert_labelme_to_yolo(json_path, img_width, img_height)
        
        if not yolo_lines:
            print(f"Warning: No valid labels in {json_path}")
            continue
        
        shutil.copy(img_path, val_img_dir / img_name)
        label_path = val_label_dir / (json_path.stem + '.txt')
        label_path.write_text('\n'.join(yolo_lines))
    
    # Create data.yaml
    data_yaml = f"""# Balloon detection dataset
path: {OUTPUT_DIR.absolute().as_posix()}
train: images/train
val: images/val

# Classes
names:
  0: blue_balloon
  1: red_balloon
"""
    
    yaml_path = OUTPUT_DIR / 'data.yaml'
    yaml_path.write_text(data_yaml)
    
    print(f"\n✓ Dataset prepared successfully!")
    print(f"  Output directory: {OUTPUT_DIR}")
    print(f"  Training images: {len(list(train_img_dir.glob('*.jpg')))}")
    print(f"  Validation images: {len(list(val_img_dir.glob('*.jpg')))}")
    print(f"  data.yaml created: {yaml_path}")
    print(f"\nReady to train! Run: python train_balloons.py")

if __name__ == '__main__':
    main()
