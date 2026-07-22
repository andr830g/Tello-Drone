from pynput import keyboard

from src.Actions import Action, KeyboardAction

class ActionControl:
    def __init__(self):
        self.is_flying = False

        self.pressed_keys = set()
        self.listener = keyboard.Listener(
            on_press=self.on_press,
            on_release=self.on_release
        )
    
    def on_press(self, key):
        try:
            self.pressed_keys.add(key.char.lower())
        except AttributeError:
            self.pressed_keys.add(key)

    def on_release(self, key):
        try:
            self.pressed_keys.discard(key.char.lower())
        except AttributeError:
            self.pressed_keys.discard(key)
    
    def start(self):
        self.listener.start()
    
    def stop(self):
        self.listener.stop()
    
    def compute(self):
        action = Action.FLY

        # takeoff / land / quit / manual mode / tracking mode
        if KeyboardAction.TAKEOFF.value in self.pressed_keys:
            self.pressed_keys.discard(KeyboardAction.TAKEOFF.value)
            if self.is_flying:
                action = Action.LAND
                self.is_flying = False
            elif not self.is_flying:
                action = Action.TAKEOFF
                self.is_flying = True
        elif KeyboardAction.QUIT.value in self.pressed_keys:
            action = Action.QUIT
            self.is_flying = False
        elif KeyboardAction.MANUAL.value in self.pressed_keys:
            self.pressed_keys.discard(KeyboardAction.MANUAL.value)
            action = Action.MANUAL
        elif KeyboardAction.TRACKING.value in self.pressed_keys:
            self.pressed_keys.discard(KeyboardAction.TRACKING.value)
            action = Action.TRACKING

        return action



class KeyboardControl:
    def __init__(self, speed, turn_speed):
        self.speed = speed
        self.turn_speed = turn_speed

        self.pressed_keys = set()
        self.listener = keyboard.Listener(
            on_press=self.on_press,
            on_release=self.on_release
        )
    
    def on_press(self, key):
        try:
            self.pressed_keys.add(key.char.lower())
        except AttributeError:
            self.pressed_keys.add(key)

    def on_release(self, key):
        try:
            self.pressed_keys.discard(key.char.lower())
        except AttributeError:
            self.pressed_keys.discard(key)
    
    def get_controls_description(self):
        return "WASD & Arrows"
    
    def start(self):
        self.listener.start()
    
    def stop(self):
        self.listener.stop()
    
    def compute(self):
        # initialize hover
        lr, fb, ud, yaw = 0, 0, 0, 0

        # up / down
        if 'w' in self.pressed_keys:
            ud = self.speed
        elif 's' in self.pressed_keys:
            ud = -self.speed

        # yaw left / right
        if 'a' in self.pressed_keys:
            yaw = -self.turn_speed
        elif 'd' in self.pressed_keys:
            yaw = self.turn_speed

        # forward / backward
        if keyboard.Key.up in self.pressed_keys:
            fb = self.speed
        elif keyboard.Key.down in self.pressed_keys:
            fb = -self.speed

        # Strafe left / right
        if keyboard.Key.left in self.pressed_keys:
            lr = -self.speed
        elif keyboard.Key.right in self.pressed_keys:
            lr = self.speed

        return [lr, fb, ud, yaw]



class SimpleTrackingControl:
    def __init__(self, width, height):
        """
        Simple Tracking Controller based on pure proportional control.
        """
        self.width = width
        self.height = height

        # tuning constants
        #self.K_lr = 30
        self.constant_fb = 30
        self.constant_ud = 30
        self.constant_yaw = 30
        self.detection_desired_area = 0.3
        self.max_speed = 10

        # jittering error thresholds
        self.jittering_x_error = 0.05
        self.jittering_y_error = 0.05
        self.jittering_area_error = 0.05

        # initialize values
        self.detection_center_x = 0
        self.detection_center_y = 0
        self.detection_box_area = 0
        self.detection_error_x = 0
        self.detection_error_y = 0
        self.detection_error_area = 0
    
    def get_controls_description(self):
        return "None"
    
    def start(self):
        pass
    
    def stop(self):
        pass
    
    def compute(self, detection):
        lr, fb, ud, yaw = 0, 0, 0, 0

        # hover if no detection
        if detection is None:
            return [lr, fb, ud, yaw]
        
        self.detection_center_x, self.detection_center_y = detection["center"]
        self.detection_error_x = (self.detection_center_x - self.width/2)/(self.width/2) # normalize [-1, 1]
        self.detection_error_y = (self.detection_center_y - self.height/2)/(self.height/2) # normalize [-1, 1]

        # yaw control
        yaw = self.constant_yaw*self.detection_error_x

        # no left/right control
        lr = 0

        # up/down control
        ud = -self.constant_ud*self.detection_error_y

        # forward/back control based on box size
        x1, y1, x2, y2 = detection["bbox"]
        self.detection_box_area = (x2 - x1)*(y2 - y1)/(self.width*self.height) # normalize [0, 1]
        self.detection_error_area = self.detection_desired_area - self.detection_box_area
        fb = self.constant_fb*self.detection_error_area

        # remove jittering error
        if abs(self.detection_error_x) < self.jittering_x_error:
            yaw = 0
        if abs(self.detection_error_y) < self.jittering_y_error:
            ud = 0
        if abs(self.detection_error_area) < self.jittering_area_error:
            fb = 0

        # clamp RC values
        tracking_rc = [int(lr), int(fb), int(ud), int(yaw)]
        tracking_rc = [max(-self.max_speed, min(self.max_speed, c)) for c in tracking_rc]

        return tracking_rc
