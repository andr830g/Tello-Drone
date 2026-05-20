from ultralytics import YOLO
import os

class NoDetector:
    def __init__(self):
        pass

    def detect_person(self, frame):
        return None
    
    def can_detect(self):
        return False



class YOLODetector:
    def __init__(self):
        # Look for models in the project root/models directory
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        model_path = os.path.join(project_root, 'models', 'yolov8n.pt')
        self.model = YOLO(model_path) # small + fast

    def detect_person(self, frame):
        results = self.model(frame, verbose=False)[0]
        
        best_box = None
        best_conf = 0

        for box in results.boxes:
            cls = int(box.cls[0])
            conf = float(box.conf[0])

            # COCO class 0 = person
            if cls == 0 and conf > best_conf:
                best_conf = conf
                best_box = box.xyxy[0].tolist()

        if best_box is None:
            return None

        x1, y1, x2, y2 = best_box
        cx = int((x1 + x2) / 2)
        cy = int((y1 + y2) / 2)

        detection = {
            "bbox": best_box,
            "center": (cx, cy),
            "confidence": best_conf
        }

        return detection
    
    def can_detect(self):
        return True
