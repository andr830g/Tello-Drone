import threading
import time

class TelloVideoWrapper:
    def __init__(self, tello_drone, fps):
        self.tello = tello_drone
        self.fps = fps
        self.frame = None
        self.is_streaming = False
        self.frame_reader = None
        self.thread = None
    
    def start(self):
        self.is_streaming = True
        self.tello.streamon()
        self.frame_reader = self.tello.get_frame_read()

        # start background video thread
        self.thread = threading.Thread(target=self.update, daemon=True)
        self.thread.start()

    def update(self):
        delay = 1/float(self.fps)

        while self.is_streaming:
            self.frame = self.frame_reader.frame
            time.sleep(delay)

    def stop(self):
        self.is_streaming = False
        self.thread.join()
        self.tello.streamoff()