"""
YOLOv8 Custom Training Script for Aircraft Defect Detection

This script trains a YOLOv8 model to detect these defect classes:
  0: seat_tear
  1: seat_stain
  2: scratch
  3: damage
  4: burn

USAGE:
  1. Prepare dataset in YOLO format (see dataset.yaml below)
  2. Run: python train_yolo.py
  3. Trained model saved to runs/detect/zigmar_defect/weights/best.pt
  4. Copy best.pt to backend/ai_models/aircraft_defect.pt

DATASET STRUCTURE:
  datasets/
    aircraft_defects/
      images/
        train/
          img001.jpg
          img002.jpg
        val/
          img050.jpg
      labels/
        train/
          img001.txt    (YOLO format: class cx cy w h)
          img002.txt
        val/
          img050.txt
"""

import os
import yaml
from pathlib import Path


def create_dataset_yaml():
    """Create the YOLO dataset configuration file."""
    dataset_config = {
        "path": str(Path("./datasets/aircraft_defects").resolve()),
        "train": "images/train",
        "val": "images/val",
        "names": {
            0: "seat_tear",
            1: "seat_stain",
            2: "scratch",
            3: "damage",
            4: "burn",
        },
    }

    os.makedirs("datasets/aircraft_defects/images/train", exist_ok=True)
    os.makedirs("datasets/aircraft_defects/images/val", exist_ok=True)
    os.makedirs("datasets/aircraft_defects/labels/train", exist_ok=True)
    os.makedirs("datasets/aircraft_defects/labels/val", exist_ok=True)

    yaml_path = "datasets/aircraft_defects/dataset.yaml"
    with open(yaml_path, "w") as f:
        yaml.dump(dataset_config, f, default_flow_style=False)

    print(f"Dataset config created: {yaml_path}")
    return yaml_path


def train():
    """Train YOLOv8 model on aircraft defect dataset."""
    from ultralytics import YOLO

    yaml_path = create_dataset_yaml()

    # Start from pretrained YOLOv8 nano (fastest) or small
    model = YOLO("yolov8n.pt")  # Options: yolov8n.pt, yolov8s.pt, yolov8m.pt

    results = model.train(
        data=yaml_path,
        epochs=100,
        imgsz=640,
        batch=16,
        name="zigmar_defect",
        patience=20,           # Early stopping
        save=True,
        device=0,              # GPU 0. Use 'cpu' if no GPU
        workers=4,
        # Augmentation
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        degrees=10,
        translate=0.1,
        scale=0.5,
        fliplr=0.5,
        mosaic=1.0,
    )

    # Copy best model to production path
    best_model = Path("runs/detect/zigmar_defect/weights/best.pt")
    dest = Path("../backend/ai_models/aircraft_defect.pt")
    dest.parent.mkdir(parents=True, exist_ok=True)

    if best_model.exists():
        import shutil
        shutil.copy(best_model, dest)
        print(f"\n✅ Model saved to: {dest}")
    else:
        print("\n⚠️ Training completed but best.pt not found. Check runs/detect/zigmar_defect/")

    return results


def validate():
    """Validate trained model."""
    from ultralytics import YOLO

    model_path = "../backend/ai_models/aircraft_defect.pt"
    if not os.path.exists(model_path):
        print("Model not found. Train first.")
        return

    model = YOLO(model_path)
    results = model.val(data="datasets/aircraft_defects/dataset.yaml")
    print(f"mAP50: {results.box.map50:.4f}")
    print(f"mAP50-95: {results.box.map:.4f}")


def predict_image(image_path: str):
    """Run inference on a single image."""
    from ultralytics import YOLO

    model_path = "../backend/ai_models/aircraft_defect.pt"
    if not os.path.exists(model_path):
        print("Using pretrained model (custom model not found)")
        model_path = "yolov8n.pt"

    model = YOLO(model_path)
    results = model(image_path, conf=0.25)

    for result in results:
        boxes = result.boxes
        print(f"\nDetections in {image_path}:")
        if boxes is not None and len(boxes) > 0:
            for box in boxes:
                cls = int(box.cls[0])
                conf = float(box.conf[0])
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                class_names = {0: "seat_tear", 1: "seat_stain", 2: "scratch", 3: "damage", 4: "burn"}
                print(f"  {class_names.get(cls, f'class_{cls}')}: {conf:.2%} [{x1:.0f},{y1:.0f},{x2:.0f},{y2:.0f}]")
        else:
            print("  No defects detected.")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="ZIGMAR YOLOv8 Aircraft Defect Training")
    parser.add_argument("--mode", choices=["setup", "train", "validate", "predict"], default="setup")
    parser.add_argument("--image", type=str, help="Image path for prediction")
    args = parser.parse_args()

    if args.mode == "setup":
        create_dataset_yaml()
        print("\n📁 Dataset directories created. Add your labeled images:")
        print("   datasets/aircraft_defects/images/train/")
        print("   datasets/aircraft_defects/labels/train/")
        print("\nLabel format (YOLO): class_id center_x center_y width height")
        print("Example: 0 0.5 0.5 0.3 0.2")
        print("\nClasses: 0=seat_tear, 1=seat_stain, 2=scratch, 3=damage, 4=burn")
    elif args.mode == "train":
        train()
    elif args.mode == "validate":
        validate()
    elif args.mode == "predict":
        if not args.image:
            print("Provide --image path")
        else:
            predict_image(args.image)
