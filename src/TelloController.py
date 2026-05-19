from djitellopy import Tello
from pynput import keyboard
import cv2
import time

from TelloVideoWrapper import TelloVideoWrapper
from ControlStrategy import KeyboardStrategy
from Actions import Action

class TelloController:
    def __init__(self, control_strategy, video_fps=30, video_width=960, video_height=720):
        self.control_strategy = control_strategy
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

    def update_video(self):
        if self.video.frame is not None:
            frame = cv2.resize(self.video.frame, (self.video_width, self.video_height))
            cv2.imshow("Tello Stream", frame)
        cv2.waitKey(1)

    def run(self):
        self.video.start()
        self.control_strategy.start()

        while self.running:
            data = self.control_strategy.compute()
            action, current_rc = data['action'], data['movement']

            # ---- commands ----
            if action == Action.TAKEOFF:
                print("Takeoff")
                self.drone.takeoff()
            elif action == Action.LAND:
                print("Land")
                self.drone.land()
            elif action == Action.QUIT:
                print("Quit")
                self.running = False
            elif action == Action.FLY:
                # update rc has changed
                if current_rc != self.last_rc:
                    self.drone.send_rc_control(*current_rc)
                    self.last_rc = current_rc

            self.update_video()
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
        self.control_strategy.stop()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    control_strategy = KeyboardStrategy(speed=40, turn_speed=60)
    controller = TelloController(control_strategy=control_strategy)
    controller.run()
