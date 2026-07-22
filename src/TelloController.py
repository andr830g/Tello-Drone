from pynput import keyboard
import cv2
import time

from src.TelloVideoWrapper import TelloVideoWrapper
from src.Actions import Action, KeyboardAction

class TelloController:
    def __init__(self, drone, action_strategy,manual_strategy, tracking_strategy, detector, video_fps, video_width, video_height):
        self.video_fps = video_fps
        self.video_width = video_width
        self.video_height = video_height

        self.running = True
        self.last_rc = [0, 0, 0, 0]

        # drone setup
        self.drone = drone
        self.drone.connect()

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
        #
        # TODO: make frontend compositional strategy
        #

        if self.video.frame is None:
            return 
        
        frame = self.video.frame.copy()
        h_frame, w_frame = frame.shape[:2]

        # ---------------------------
        # DETECTION OVERLAY
        # ---------------------------
        if self.last_detection:
            cx, cy = self.last_detection['center']
            x1, y1, x2, y2 = map(int, self.last_detection['bbox'])

            cv2.circle(frame, (cx, cy), 3, (0, 255, 0), -1)
            cv2.line(frame, (cx, cy),
                    (w_frame//2, h_frame//2),
                    (0, 255, 0), 2)

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
            cv2.putText(frame, 'PERSON', (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        
        # ---------------------------
        # MODE UI
        # ---------------------------
        def draw_button(x, y, w, h, label, active):
            if active:
                bg = (255, 255, 255)   # white
                text_color = (0, 0, 0)  # black
                border = (0, 0, 0)
            else:
                bg = (180, 180, 180)   # grey
                text_color = (80, 80, 80)
                border = (80, 80, 80)
            
            cv2.rectangle(frame, (x, y), (x + w, y + h), bg, -1) # background
            cv2.rectangle(frame, (x, y), (x + w, y + h), border, 1) # border
            cv2.putText(frame, label, (x + 10, y + 28),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, text_color, 2) # text

        draw_button(10, 10, 130, 40,
                    f"MANUAL ({KeyboardAction.MANUAL.value})",
                    not self.follow_mode)

        label = f"TRACKING ({KeyboardAction.TRACKING.value})" if self.detector.can_detect() else "NO DETECTOR"
        draw_button(150, 10, 150, 40,
                    label,
                    self.follow_mode)

        label = "LAND" if self.action_strategy.is_flying else "TAKEOFF"
        draw_button(310, 10, 140, 40,
                    f"{label} ({KeyboardAction.TAKEOFF.value})",
                    True)

        draw_button(460, 10, 100, 40,
                    f"QUIT ({KeyboardAction.QUIT.value})",
                    True)
        
        battery = self.drone.get_battery()
        temperature = self.drone.get_temperature()
        status_text = f'Battery: {battery}%    Temp: {temperature}C'
        cv2.putText(frame, status_text, (850, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # Battery warning color overlay
        if battery < 20:
            cv2.putText(frame, "LOW BATTERY WARNING", (850, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        if temperature > 60:
            cv2.putText(frame, "HIGH TEMPERATURE WARNING", (850, 110),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        # ---------------------------
        # STATUS BAR
        # ---------------------------
        # show controls
        controls_description = self.tracking_strategy.get_controls_description() if self.follow_mode else self.manual_strategy.get_controls_description()
        cv2.putText(frame, f"Controls: {controls_description}", (10, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Show detection box area
        if self.follow_mode:
            detection_box_area = round(100*self.tracking_strategy.detection_box_area, 0)
            detection_desired_area = round(100*self.tracking_strategy.detection_desired_area, 0)
            cv2.putText(frame, f"Detection area: {detection_box_area}% (goal {detection_desired_area}%)", (10, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # ---------------------------
        # FINAL RENDER
        # ---------------------------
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
            elif action == Action.TRACKING and self.detector.can_detect():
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

