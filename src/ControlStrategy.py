from pynput import keyboard
from Actions import Action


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



class TrackingControl:
    def __init__(self, video_width, video_height):
        self.video_width = video_width
        self.video_height = video_height

        # tuning constants
        self.K_yaw = 0.2
        self.K_ud = 0.2
        self.K_fb = 0.05
        self.desired_area = 430000
        self.max_speed = 10
    
    def start(self):
        pass
    
    def stop(self):
        pass
    
    def compute(self, detection):
        tracking_rc = [0, 0, 0, 0]

        # hover if no detection
        if detection is None:
            return tracking_rc
        
        #
        # TODO: fix
        #

        cx, cy = detection["center"]
        err_x = cx - self.video_width // 2
        err_y = cy - self.video_height // 2

        # yaw control
        tracking_rc[3] = int(self.K_yaw * err_x)

        # up/down control
        tracking_rc[2] = -int(self.K_ud * err_y)

        # forward/back control based on box size
        x1, y1, x2, y2 = detection["bbox"]
        box_area = (x2 - x1) * (y2 - y1)

        area_error = self.desired_area - box_area
        print(box_area)

        tracking_rc[1] = int(self.K_fb * area_error)

        # clamp RC values
        tracking_rc = [max(-self.max_speed, min(self.max_speed, v)) for v in tracking_rc]

        return tracking_rc
