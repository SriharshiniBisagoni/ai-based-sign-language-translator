import os
import cv2
import mediapipe as mp
import pickle
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# ---------------- MEDIAPIPE ----------------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=True)

# ---------------- DATASET ----------------
dataset_path = "dataset/indian"  # make sure this folder exists and has subfolders for each label
data = []
labels = []

print("Loading images...")

for label in os.listdir(dataset_path):
    label_path = os.path.join(dataset_path, label)
    if os.path.isdir(label_path):
        count = 0
        for img_name in os.listdir(label_path):
            if count >= 100:  # limit samples per class
                break
            img_path = os.path.join(label_path, img_name)
            img = cv2.imread(img_path)
            if img is None:
                continue
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            results = hands.process(img_rgb)
            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    landmarks = []
                    for lm in hand_landmarks.landmark:
                        landmarks.append(lm.x)
                        landmarks.append(lm.y)
                    if len(landmarks) == 42:
                        data.append(landmarks)
                        labels.append(label)
            count += 1

print("Total samples:", len(data))

# ---------------- TRAIN MODEL ----------------
X = np.array(data)
y = np.array(labels)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
acc = accuracy_score(y_test, y_pred)
print("Accuracy:", acc)

# ---------------- SAVE MODEL ----------------
pickle.dump(model, open("model.pkl", "wb"))
print("Model saved as model.pkl")