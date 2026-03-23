import cv2
import numpy as np
import pygame
import os


class Fireball_jutsu:
    def __init__(self):
        # Hand sign sequence for Fireball
        self.sequence = ["zero", "one", "four","two","three","four"]

        # Folder containing PNG sequence (transparent background)
        self.frames_folder = "fireball_png"   # change to your folder name
        self.sound_path = "Firestyle_sound.mp3"   # optional sound

        # Load PNG frames with alpha channel
        self.frames = []
        for file in sorted(os.listdir(self.frames_folder)):
            if file.endswith(".png"):
                img = cv2.imread(
                    os.path.join(self.frames_folder, file),
                    cv2.IMREAD_UNCHANGED  # keeps transparency
                )
                if img is not None:
                    self.frames.append(img)

        self.frame_index = 0

        # Initialize sound
        pygame.mixer.init()
        self.sound = pygame.mixer.Sound(self.sound_path)

        self.active = False
        self.sound_played = False
        self.close_lock = 0  # prevents instant close

    def activate(self):
        self.active = True
        self.sound_played = False
        self.frame_index = 0
        self.close_lock = 10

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

        # Loop animation
        if self.frame_index >= len(self.frames):
            self.frame_index = 0

        effect = self.frames[self.frame_index]
        self.frame_index += 1

        # Resize effect
        effect = cv2.resize(effect, (size, size))

        # Split RGBA
        b, g, r, a = cv2.split(effect)

        # Normalize alpha
        alpha = a / 255.0
        alpha = cv2.merge([alpha, alpha, alpha])

        h, w, _ = frame.shape

        # Keep inside screen
        x = max(0, min(x, w - size))
        y = max(0, min(y, h - size))

        roi = frame[y:y+size, x:x+size]

        foreground = cv2.merge([b, g, r])
        blended = roi * (1 - alpha) + foreground * alpha

        frame[y:y+size, x:x+size] = blended.astype(np.uint8)

        # Reduce close lock timer
        if self.close_lock > 0:
            self.close_lock -= 1

        return frame