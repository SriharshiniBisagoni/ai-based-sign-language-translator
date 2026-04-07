import cv2
import mediapipe as mp
import csv
import time

mp_hands = mp.solutions.hands
hands = mp_hands.Hands()
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

label = input("Enter label (A/B/C/HELLO): ")

sample_count = 0
max_samples = 300

with open("dataset.csv", "a", newline="") as f:
    writer = csv.writer(f)

    while True:
        success, frame = cap.read()
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:

                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                landmarks = []

                for lm in hand_landmarks.landmark:
                    landmarks.append(lm.x)
                    landmarks.append(lm.y)

                if len(landmarks) == 42 and sample_count < max_samples:

                    row = landmarks + [label]
                    writer.writerow(row)

                    sample_count += 1
                    print("Saved sample:", sample_count)

                    time.sleep(0.1)

        cv2.putText(frame, f"Samples: {sample_count}", (10,40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0),2)

        cv2.imshow("Collecting Data", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

        if sample_count >= max_samples:
            break

cap.release()
cv2.destroyAllWindows()