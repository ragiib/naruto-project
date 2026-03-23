# import cv2
# import numpy as np
# import pygame


# class Rasengan_jutsu:
#     def __init__(self):
#         self.sequence = ["fist", "palm"]
#         self.video_path = "chidori.mov"
#         self.sound_path = "Rasengan_sound.mp3"

#         self.effect = cv2.VideoCapture(self.video_path)

#         pygame.mixer.init()
#         self.sound = pygame.mixer.Sound(self.sound_path)

#         self.active = False
#         self.sound_played = False

#     def activate(self):
#         self.active = True
#         self.sound_played = False
#         self.effect.set(cv2.CAP_PROP_POS_FRAMES, 0)

#     def deactivate(self):
#         self.active = False
#         self.effect.set(cv2.CAP_PROP_POS_FRAMES, 0)

#     def update(self, frame, x, y, size):
#         if not self.active:
#             return frame

#         # Play sound once
#         if not self.sound_played:
#             self.sound.play()
#             self.sound_played = True

#         ret, effect_frame = self.effect.read()

#         if not ret:
#             self.active = False
#             return frame

#         effect_frame = cv2.resize(effect_frame, (size, size))

#         hsv = cv2.cvtColor(effect_frame, cv2.COLOR_BGR2HSV)

#         lower_blue = np.array([10, 200, 200])
#         upper_blue = np.array([130, 255, 255])
#         blue_mask = cv2.inRange(hsv, lower_blue, upper_blue)

#         lower_black = np.array([0, 0, 0])
#         upper_black = np.array([180, 255, 40])
#         black_mask = cv2.inRange(hsv, lower_black, upper_black)

#         remove_mask = cv2.bitwise_or(blue_mask, black_mask)
#         keep_mask = cv2.bitwise_not(remove_mask)

#         fg_part = cv2.bitwise_and(effect_frame, effect_frame, mask=keep_mask)

#         h, w, _ = frame.shape

#         x = max(0, min(x, w - size))
#         y = max(0, min(y, h - size))

#         roi = frame[y:y+size, x:x+size]
#         bg_part = cv2.bitwise_and(roi, roi, mask=remove_mask)

#         final = cv2.add(bg_part, fg_part)
#         frame[y:y+size, x:x+size] = final

#         return frame



# Using png sequence
import cv2
import numpy as np
import pygame
import os


class Rasengan_jutsu:
    def __init__(self):
        self.sequence = ["zero","one","two","four","three","four"]

        # Folder containing PNG frames
        self.frames_folder = "Rasengan_png"   # <-- change if needed
        self.sound_path = "Rasengan_sound.mp3"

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