from pathlib import Path
from ultralytics import YOLO

def setup_models():
    root = Path(__file__).resolve().parent
    model_dir = root/"models"
    model_dir.mkdir(exist_ok=True)

    model_path = model_dir/"yolov8n.pt"
    if model_path.exists():
        print("YOLO model already exists:", model_path)
        return

    print("Downloading YOLOv8n model...")
    YOLO(model_path)
    print("Download complete:", model_path)

if __name__ == "__main__":
    setup_models()