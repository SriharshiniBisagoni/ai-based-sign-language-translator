from flask import Flask, render_template, request, redirect, Response, jsonify
import cv2
import mediapipe as mp
import numpy as np
import pickle
import threading
import time
import pyttsx3

app = Flask(__name__)

# ---------------- LOAD MODEL ----------------
try:
    model = pickle.load(open("model.pkl", "rb"))
except FileNotFoundError:
    raise FileNotFoundError("model.pkl not found! Run train_model.py first to create it.")

# ---------------- TTS ENGINE ----------------
engine = pyttsx3.init()
engine_lock = threading.Lock()

def speak_text(text):
    with engine_lock:
        engine.say(text)
        engine.runAndWait()

# ---------------- MEDIAPIPE ----------------
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

# ---------------- GLOBALS ----------------
cap = None
sentence = ""
current_prediction = ""
last_prediction = ""
last_time = 0

# ================= ROUTES =================
@app.route("/")
def home():
    return render_template("home.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username == "admin" and password == "1234":
            return redirect("/dashboard")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    return render_template("index.html")

@app.route("/clear_sentence")
def clear_sentence():
    global sentence, last_prediction
    sentence = ""
    last_prediction = ""
    return "cleared"

@app.route("/reset_camera")
def reset_camera():
    global sentence, current_prediction, last_prediction
    sentence = ""
    current_prediction = ""
    last_prediction = ""
    return "reset"

@app.route("/get_prediction")
def get_prediction():
    global sentence, current_prediction
    display_sentence = sentence.strip()
    return jsonify({"current_sign": current_prediction or "Waiting...", "sentence": display_sentence or "---"})

@app.route("/speak")
def speak():
    global sentence
    if sentence:
        threading.Thread(target=speak_text, args=(sentence.strip(),), daemon=True).start()
    return '', 200

# ================= CAMERA STREAM =================
def generate_frames():
    global cap, sentence, current_prediction, last_prediction, last_time
    if cap is not None:
        cap.release()
    cap = cv2.VideoCapture(0)
    hands = mp_hands.Hands()

    while True:
        success, frame = cap.read()
        if not success:
            break
        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                landmarks = []
                for lm in hand_landmarks.landmark:
                    landmarks.append(lm.x)
                    landmarks.append(lm.y)
                if len(landmarks) == 42:
                    data = np.array(landmarks).reshape(1, -1)
                    prediction = model.predict(data)[0]
                    current_prediction = prediction
                    current_time = time.time()
                    if prediction != last_prediction and current_time - last_time > 1.5:
                        sentence += prediction
                        last_prediction = prediction
                        last_time = current_time
                        threading.Thread(target=speak_text, args=(sentence,), daemon=True).start()

        cv2.putText(frame, "Sentence: " + sentence, (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route("/video")
def video():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

# ================= RUN APP =================
if __name__ == "__main__":
    app.run(debug=True)