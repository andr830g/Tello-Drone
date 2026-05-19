from pynput import keyboard
from Actions import Action

class KeyboardStrategy:
    def __init__(self, speed=40, turn_speed=60):
        self.speed = speed
        self.turn_speed = turn_speed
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
        lr, fb, ud, yaw = 0, 0, 0, 0
        action = Action.FLY

        # takeoff / land / quit
        if 'e' in self.pressed_keys:
            self.pressed_keys.remove('e')
            if not self.is_flying:
                action = Action.TAKEOFF
                self.is_flying = True
        elif 'r' in self.pressed_keys:
            self.pressed_keys.remove('r')
            if self.is_flying:
                action = Action.LAND
                self.is_flying = False
        elif 'q' in self.pressed_keys:
            action = Action.QUIT
            self.is_flying = False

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

        return {'action': action, 
                'movement': [lr, fb, ud, yaw]}
