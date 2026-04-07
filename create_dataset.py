import os
import cv2
import mediapipe as mp
import csv

dataset_path = "dataset/indian"

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=True)
mp_draw = mp.solutions.drawing_utils

data = []

for label in os.listdir(dataset_path):

    folder = os.path.join(dataset_path, label)

    if not os.path.isdir(folder):
        continue

    print("Processing:", label)

    for img_name in os.listdir(folder):

        img_path = os.path.join(folder, img_name)

        image = cv2.imread(img_path)

        if image is None:
            continue

        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        results = hands.process(rgb)

        if results.multi_hand_landmarks:

            for hand_landmarks in results.multi_hand_landmarks:

                landmarks = []

                for lm in hand_landmarks.landmark:
                    landmarks.extend([lm.x, lm.y])

                if len(landmarks) == 42:
                    landmarks.append(label)
                    data.append(landmarks)

print("Total samples:", len(data))

with open("dataset.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerows(data)

print("dataset.csv created successfully")