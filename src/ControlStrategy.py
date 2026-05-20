from pynput import keyboard

from src.Actions import Action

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
        if 'e' in self.pressed_keys:
            self.pressed_keys.discard('e')
            if self.is_flying:
                action = Action.LAND
                self.is_flying = False
            elif not self.is_flying:
                action = Action.TAKEOFF
                self.is_flying = True
        elif 'q' in self.pressed_keys:
            action = Action.QUIT
            self.is_flying = False
        elif 'z' in self.pressed_keys:
            self.pressed_keys.discard('z')
            action = Action.MANUAL
        elif 'x' in self.pressed_keys:
            self.pressed_keys.discard('x')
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
        #self.K_lr = 10
        self.K_fb = 20
        self.K_ud = 20
        self.K_yaw = 20
        self.desired_area = 0.5 # area percentage
        self.max_speed = 10

        # jittering constants
        self.K_x_error = 0.05
        self.K_y_error = 0.05
        self.K_area_error = 0.03
    
    def start(self):
        pass
    
    def stop(self):
        pass
    
    def compute(self, detection):
        lr, fb, ud, yaw = 0, 0, 0, 0

        # hover if no detection
        if detection is None:
            return [lr, fb, ud, yaw]
        
        cx, cy = detection["center"]
        x_error = (cx - self.width/2)/(self.width/2) # normalize [-1, 1]
        y_error = (cy - self.height/2)/(self.height/2) # normalize [-1, 1]

        # yaw control
        yaw = self.K_yaw*x_error

        # no left/right control
        lr = 0

        # up/down control
        ud = -self.K_ud*y_error

        # forward/back control based on box size
        x1, y1, x2, y2 = detection["bbox"]
        box_area = (x2 - x1)*(y2 - y1)/(self.width*self.height) # normalize [0, 1]
        area_error = self.desired_area - box_area
        fb = self.K_fb*area_error

        # remove tiny jittering
        if abs(x_error) < self.K_x_error:
            yaw = 0
        if abs(y_error) < self.K_y_error:
            ud = 0
        if abs(area_error) < self.K_area_error:
            fb = 0

        # clamp RC values
        tracking_rc = [int(lr), int(fb), int(ud), int(yaw)]
        tracking_rc = [max(-self.max_speed, min(self.max_speed, c)) for c in tracking_rc]

        return tracking_rc
