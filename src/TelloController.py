from djitellopy import Tello
from pynput import keyboard
import cv2
import time

from TelloVideoWrapper import TelloVideoWrapper
from Actions import Action
from ControlStrategy import ActionControl, KeyboardControl, TrackingControl
from Detectors import YOLODetector

class TelloController:
    def __init__(self, action_strategy,manual_strategy, tracking_strategy, detector, video_fps, video_width, video_height):
        self.video_fps = video_fps
        self.video_width = video_width
        self.video_height = video_height

        self.running = True
        self.last_rc = [0, 0, 0, 0]

        # drone setup
        self.drone = Tello()
        self.drone.connect()

        print(f"Battery: {self.drone.get_battery()}%")
        print(f"Temperature: {self.drone.get_temperature()}°C")

        # video setup
        self.video = TelloVideoWrapper(
            tello_drone=self.drone,
            fps=self.video_fps
        )

        # action control setup
        self.action_strategy = action_strategy

        # manual control setup
        self.manual_strategy = manual_strategy

        # detector setup
        self.last_detection = None
        self.detector = detector

        # tracking control setup
        self.follow_mode = False
        self.tracking_strategy = tracking_strategy

    def update_video(self):
        if self.video.frame is not None:
            frame = self.video.frame.copy()

            if self.last_detection:
                cx, cy = self.last_detection['center']
                x1, y1, x2, y2 = map(int, self.last_detection['bbox'])
                cv2.circle(frame, (cx, cy), 10, (0, 255, 0), -1)
                cv2.line(frame, (self.video_width//2, self.video_height//2), (cx, cy), (0,255,0), 2)
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0,0,255), 2)
                cv2.putText(frame, 'PERSON', (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2)

            if not self.follow_mode:
                cv2.putText(frame, 'Manual Mode', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2)
            else:
                cv2.putText(frame, 'Tracking Mode', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2)
            
            frame = cv2.resize(frame, (self.video_width, self.video_height))
            cv2.imshow("Tello Stream", frame)

        cv2.waitKey(1)

    def run(self):
        self.video.start()
        self.action_strategy.start()
        self.manual_strategy.start()
        self.tracking_strategy.start()

        while self.running:
            # detection
            frame = self.video.frame
            if frame is not None:
                detection = self.detector.detect_person(frame)
                self.last_detection = detection
            
            # draw video
            self.update_video()

            # action controls
            action = self.action_strategy.compute()

            if action == Action.TAKEOFF:
                print("Takeoff")
                self.drone.takeoff()
            elif action == Action.LAND:
                print("Land")
                self.drone.land()
            elif action == Action.QUIT:
                print("Quit")
                self.running = False
            elif action == Action.MANUAL:
                print('Manual mode')
                self.follow_mode = False
            elif action == Action.TRACKING:
                print('Tracking mode')
                self.follow_mode = True
            elif action == Action.FLY:
                pass
            
            if not self.follow_mode:
                # manual mode
                manual_rc = self.manual_strategy.compute()
                if manual_rc != self.last_rc:
                    # update if rc has changed
                    self.drone.send_rc_control(*manual_rc)
                    self.last_rc = manual_rc
            else:
                # tracking mode
                tracking_rc = self.tracking_strategy.compute(detection)
                if tracking_rc != self.last_rc:
                    # update if rc has changed
                    self.drone.send_rc_control(*tracking_rc)
                    self.last_rc = tracking_rc

            time.sleep(0.02)
        
        self.cleanup()

    def cleanup(self):
        print("Landing and shutting down...")
        try:
            self.drone.send_rc_control(0, 0, 0, 0)
            self.drone.land()
        except:
            pass
        self.video.stop()
        self.action_strategy.stop()
        self.manual_strategy.stop()
        self.tracking_strategy.stop()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    action_strategy = ActionControl()
    manual_strategy = KeyboardControl(speed=20, turn_speed=30)
    tracking_strategy = TrackingControl(video_width=960, video_height=720)
    detector = YOLODetector()

    controller = TelloController(
        action_strategy=action_strategy,
        manual_strategy=manual_strategy, 
        tracking_strategy=tracking_strategy, 
        detector=detector,
        video_fps=30, 
        video_width=960, 
        video_height=720
    )
    controller.run()
