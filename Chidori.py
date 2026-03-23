import cv2
import numpy as np
import pygame
import os


class Chidori_jutsu:
    def __init__(self):
        self.sequence = ["zero","one","three","four","two","four"]

        # Folder containing PNG frames
        self.frames_folder = "chid_new"   # <-- change if needed
        self.sound_path = "Chidori_sound.mp3"

        # Load PNG frames with alpha
        self.frames = []
        for file in sorted(os.listdir(self.frames_folder)):
            if file.endswith(".png"):
                img = cv2.imread(
                    os.path.join(self.frames_folder, file),
                    cv2.IMREAD_UNCHANGED  # IMPORTANT (keeps transparency)
                )
                self.frames.append(img)

        self.frame_index = 0

        pygame.mixer.init()
        self.sound = pygame.mixer.Sound(self.sound_path)

        self.active = False
        self.sound_played = False
        self.close_lock = 0

    def activate(self):
        self.active = True
        self.sound_played = False
        self.frame_index = 0
        self.close_lock = 10  # prevents instant close

    def deactivate(self):
        self.active = False
        self.frame_index = 0

    def update(self, frame, x, y, size):
        if not self.active:
            return frame

        # Play sound once
        if not self.sound_played:
            self.sound.play()
            self.sound_played = True

        # Loop animation instead of stopping
        if self.frame_index >= len(self.frames):
            self.frame_index = 0

        effect = self.frames[self.frame_index]
        self.frame_index += 1

        effect = cv2.resize(effect, (size, size))

        # Split RGBA
        b, g, r, a = cv2.split(effect)

        alpha = a / 255.0
        alpha = cv2.merge([alpha, alpha, alpha])

        h, w, _ = frame.shape

        x = max(0, min(x, w - size))
        y = max(0, min(y, h - size))

        roi = frame[y:y+size, x:x+size]

        foreground = cv2.merge([b, g, r])
        blended = roi * (1 - alpha) + foreground * alpha

        frame[y:y+size, x:x+size] = blended.astype(np.uint8)

        if self.close_lock > 0:
            self.close_lock -= 1

        return frame