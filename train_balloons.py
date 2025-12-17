"""
Train YOLOv8 model on blue and red balloon dataset
"""
from ultralytics import YOLO
from pathlib import Path

# Paths
SCRIPT_DIR = Path(__file__).parent
DATA_YAML = SCRIPT_DIR / 'balloon_training' / 'data.yaml'
OUTPUT_DIR = SCRIPT_DIR / 'runs'

def main():
    # Check if data.yaml exists
    if not DATA_YAML.exists():
        print(f"Error: {DATA_YAML} not found!")
        print("Run 'python prepare_dataset.py' first to prepare the dataset.")
        return
    
    print("Starting training...")
    print(f"Dataset: {DATA_YAML}")
    
    # Load pretrained YOLOv8n model
    model = YOLO('yolov8n.pt')
    
    # Train the model
    results = model.train(
        data=str(DATA_YAML),
        epochs=100,
        imgsz=640,
        batch=16,
        name='color_balloon_model',
        patience=20,  # Early stopping
        save=True,
        device='cpu',  # Change to 0 for GPU
        workers=2,
    )
    
    print("\n✓ Training completed!")
    print(f"  Best model: {OUTPUT_DIR / 'color_balloon_model' / 'weights' / 'best.pt'}")
    print(f"  Copy this to TUBITAK folder and update config.py")

if __name__ == '__main__':
    main()
