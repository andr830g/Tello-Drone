from djitellopy import Tello
from test.TelloMock import TelloMock

from src.TelloController import TelloController
from src.ControlStrategy import ActionControl, KeyboardControl, SimpleTrackingControl
from src.Detectors import NoDetector, YOLODetector

if __name__ == "__main__":
    drone = TelloMock(battery=9, temperature=70)
    action_strategy = ActionControl()
    manual_strategy = KeyboardControl(speed=20, turn_speed=30)
    tracking_strategy = SimpleTrackingControl(width=960, height=720)
    detector = YOLODetector()
    #detector = NoDetector()

    controller = TelloController(
        drone=drone,
        action_strategy=action_strategy,
        manual_strategy=manual_strategy, 
        tracking_strategy=tracking_strategy, 
        detector=detector,
        video_fps=30, 
        video_width=960, 
        video_height=720
    )
    controller.run()
