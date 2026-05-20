import os
import cv2

class TelloMock:
    def __init__(self):
        # Robust pathing to assets
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        image_path = os.path.join(base_path, 'assets', 'Person_image.png')
        self.frame = cv2.imread(image_path)

    def connect(self):
        print('Tello Mock: Connected')

    def streamon(self):
        print('Tello Mock: Stream On')

    def streamoff(self):
        print('Tello Mock: Stream Off')

    def takeoff(self):
        print('Tello Mock: Takeoff')

    def land(self):
        print('Tello Mock: Land')

    def get_frame_read(self):
        return self

    def send_rc_control(self, lr, fb, ud, yaw):
        print(f'Tello Mock: RC control {lr}, {fb}, {ud}, {yaw}')

    def get_battery(self):
        print('Tello Mock: Battery Status')
        return 100

    def get_temperature(self):
        print('Tello Mock: Temperature Reading')
        return 30