import cv2
import mediapipe as mp
import numpy as np
import pygame

# ----------------------------
# Initialize
# ----------------------------
cap = cv2.VideoCapture(0)
effect = cv2.VideoCapture("Rasengan.mov")

# Initialize sound system
pygame.mixer.init()
jutsu_sound = pygame.mixer.Sound("Rasengan_sound.mp3")

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# Jutsu sequence (demo)
required_sequence = ["fist", "palm"]
user_sequence = []
jutsu_active = False
sound_played= False

# ----------------------------
# Simple Hand Sign Classifier
# ----------------------------
def detect_sign(hand_landmarks):
    # Finger tip landmarks
    tips = [8, 12, 16, 20]

    fingers_up = 0
    for tip in tips:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            fingers_up += 1

    if fingers_up == 0:
        return "fist"
    elif fingers_up == 4:
        return "palm"
    else:
        return "unknown"

# ----------------------------
# Main Loop
# ----------------------------
while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:

        for hand_landmarks in results.multi_hand_landmarks:

            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Detect sign
            sign = detect_sign(hand_landmarks)

            # Sequence logic
            if sign == required_sequence[len(user_sequence)]:
                user_sequence.append(sign)

            if user_sequence == required_sequence:
                jutsu_active = True
                user_sequence = []
                sound_played= False

            # Get right hand base position
            size = 400

            px = (
                hand_landmarks.landmark[5].x +
                hand_landmarks.landmark[9].x +
                hand_landmarks.landmark[13].x +
                hand_landmarks.landmark[17].x
            ) / 4

            py = (
                hand_landmarks.landmark[5].y +
                hand_landmarks.landmark[9].y +
                hand_landmarks.landmark[13].y +
                hand_landmarks.landmark[17].y
            ) / 4

            x = int(px * w) - size // 2
            y = int(py * h) - size // 2

            # ----------------------------
            # PLAY EFFECT IF JUTSU ACTIVE
            # ----------------------------
            if jutsu_active:

                # Play sound once
                if not sound_played:
                    jutsu_sound.play()
                    sound_played = True

                ret2, effect_frame = effect.read()

                if not ret2:
                    effect.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    ret2, effect_frame = effect.read()
                    jutsu_active = False

                # Resize effect
                effect_frame = cv2.resize(effect_frame, (size, size))

                # Convert to HSV
                hsv = cv2.cvtColor(effect_frame, cv2.COLOR_BGR2HSV)

                # ---- Remove BLUE ----
                lower_blue = np.array([10, 200, 200])
                upper_blue = np.array([130, 255, 255])
                blue_mask = cv2.inRange(hsv, lower_blue, upper_blue)

                # ---- Remove BLACK ----
                lower_black = np.array([0, 0, 0])
                upper_black = np.array([180, 255, 40])
                black_mask = cv2.inRange(hsv, lower_black, upper_black)

                # Combine masks
                remove_mask = cv2.bitwise_or(blue_mask, black_mask)

                # Invert mask (keep fire only)
                keep_mask = cv2.bitwise_not(remove_mask)

                # Apply mask
                fg_part = cv2.bitwise_and(effect_frame, effect_frame, mask=keep_mask)

                # Prepare background
                roi = frame[y:y+size, x:x+size]
                bg_part = cv2.bitwise_and(roi, roi, mask=remove_mask)

                # Combine
                final = cv2.add(bg_part, fg_part)

                frame[y:y+size, x:x+size] = final

    cv2.imshow("Naruto Jutsu System", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
effect.release()
cv2.destroyAllWindows()