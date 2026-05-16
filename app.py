from flask import Flask, render_template, Response, jsonify
from flask_cors import CORS

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import cv2
import mediapipe as mp
import tensorflow as tf
import numpy as np
import pyautogui
import time
import webbrowser

# =========================
# FLASK
# =========================
app = Flask(__name__)
CORS(app)

# =========================
# GLOBAL VARIABLES
# =========================
current_gesture = "No Hand"

last_action_time = 0
cooldown = 2

# =========================
# LOAD MODEL
# =========================
model = tf.keras.models.load_model(
    "best_hand_model.h5",
    compile=False
)

# =========================
# LOAD LABELS
# =========================
with open("labels.txt", "r") as f:
    labels = [line.strip() for line in f.readlines()]

# =========================
# MEDIAPIPE
# =========================
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# =========================
# CAMERA
# =========================
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

cap.set(3, 640)
cap.set(4, 480)

# =========================
# PREDICTION FUNCTION
# =========================
def predict_gesture(hand_landmarks):

    landmarks = []

    for lm in hand_landmarks.landmark:

        landmarks.extend([lm.x, lm.y, lm.z])

    data = np.array(
        landmarks,
        dtype=np.float32
    ).reshape(1, -1)

    prediction = model.predict(data, verbose=0)

    class_id = np.argmax(prediction)

    confidence = float(prediction[0][class_id])

    label = labels[class_id]

    return label, confidence

# =========================
# COMPUTER CONTROL
# =========================
def control_computer(label, hand_landmarks):

    global last_action_time

    current_time = time.time()

    label = label.lower()

    try:

        # =========================
        # MOUSE CONTROL
        # =========================
        if label == "three":

            screen_width, screen_height = pyautogui.size()

            # Index Finger Tip
            index_finger = hand_landmarks.landmark[8]

            x = int(index_finger.x * screen_width)
            y = int(index_finger.y * screen_height)

            # Move Mouse
            pyautogui.moveTo(x, y, duration=0.1)

            return

        # =========================
        # COOLDOWN
        # =========================
        if current_time - last_action_time < cooldown:
            return

        # =========================
        # PLAY / PAUSE
        # =========================
        if label == "stop":

            os.system(
                "rundll32.exe user32.dll,LockWorkStation"
            )
        #======================
        #ENTER
        #=====================
        elif label == "stop_inverted":
         pyautogui.press("enter")
        # =========================
        # VOLUME UP
        # =========================
        elif label == "like":

            pyautogui.press("volumeup")
        #=====================
        #click
        # =========================
        elif label == "ok":
            pyautogui.click()

        # VOLUME DOWN
        # =========================
        elif label == "dislike":

            pyautogui.press("volumedown")

        # =========================
        # NEXT
        # =========================
        elif label == "peace":
          pyautogui.hotkey("win","shift","s")           
             

        # =========================
        # PREVIOUS
        # =========================
        elif label == "peace_inverted":

            pyautogui.hotkey("win", "d")

        # =========================
        # MUTE
        # =========================
        elif label == "mute":

            pyautogui.press("volumemute")

        # =========================
        # LOCK COMPUTER
        # =========================
        elif label == "fist":

            os.system("start chrome")
            

        # =========================
        # ESCAPE
        # =========================
        elif label == "palm":

            pyautogui.press("esc")

        # =========================
        # OPEN CHROME
        # =========================
        elif label == "rock":

            pyautogui.scroll(+500)

        
        # =========================
        # SCROLL DOWN
        # =========================
        elif label == "one":

            pyautogui.scroll(-500)

        # =========================
        # OPEN WHATSAPP
        # =========================
        elif label == "call":

            webbrowser.open("https://web.whatsapp.com")

        # =========================
        # MINIMIZE WINDOW
        # =========================
        elif label == "three2":

            pyautogui.hotkey("win", "down")

        # =========================
        # MAXIMIZE WINDOW
        # =========================
        elif label == "four":

            pyautogui.hotkey("win", "up")

        last_action_time = current_time
        
    except Exception as e:

        print("Control Error:", e)

# =========================
# VIDEO GENERATOR
# =========================
def generate_frames():

    global current_gesture

    frame_count = 0

    last_label = "Detecting"
    last_confidence = 0

    while True:

        success, frame = cap.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)

        frame = cv2.resize(frame, (640, 480))

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        rgb.flags.writeable = False

        result = hands.process(rgb)

        rgb.flags.writeable = True

        current_gesture = "No Hand"

        # =========================
        # HAND DETECTION
        # =========================
        if result.multi_hand_landmarks:

            for hand_landmarks in result.multi_hand_landmarks:

                mp_draw.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS
                )

                frame_count += 1

                # =========================
                # PREDICTION
                # =========================
                if frame_count % 5 == 0:

                    label, confidence = predict_gesture(
                        hand_landmarks
                    )

                    last_label = label
                    last_confidence = confidence

                label = last_label
                confidence = last_confidence

                # =========================
                # HIGH CONFIDENCE
                # =========================
                if confidence >= 0.70:

                    current_gesture = label

                    color = (0, 255, 0)

                    # CONTROL COMPUTER
                    control_computer(
                        label,
                        hand_landmarks
                    )

                else:

                    current_gesture = "Detecting..."

                    color = (0, 255, 255)

                text = (
                    f"{current_gesture} "
                    f"({int(confidence * 100)}%)"
                )

                # =========================
                # UI BOX
                # =========================
                cv2.rectangle(
                    frame,
                    (20, 20),
                    (620, 90),
                    (0, 0, 0),
                    -1
                )

                cv2.putText(
                    frame,
                    text,
                    (40, 70),
                    cv2.FONT_HERSHEY_DUPLEX,
                    1,
                    color,
                    2,
                    cv2.LINE_AA
                )

        else:

            cv2.rectangle(
                frame,
                (20, 20),
                (320, 90),
                (0, 0, 0),
                -1
            )

            cv2.putText(
                frame,
                "No Hand",
                (40, 65),
                cv2.FONT_HERSHEY_DUPLEX,
                1.2,
                (0, 0, 255),
                2,
                cv2.LINE_AA
            )

        # =========================
        # STREAM
        # =========================
        ret, buffer = cv2.imencode(
            '.jpg',
            frame,
            [cv2.IMWRITE_JPEG_QUALITY, 70]
        )

        frame = buffer.tobytes()

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' +
            frame +
            b'\r\n'
        )

# =========================
# ROUTES
# =========================
@app.route('/')
def home():

    return render_template("index.html")

@app.route('/about')
def about():

    return render_template("about.html")

@app.route('/contact')
def contact():

    return render_template("contact.html")

@app.route('/video')
def video():

    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )

@app.route('/gesture')
def gesture():

    global current_gesture

    return jsonify({
        "gesture": current_gesture
    })

# =========================
# RUN
# =========================
if __name__ == "__main__":
 port = int(os.environ.get("PORT",5000))
 
 app.run(
        host="0.0.0.0",
        port=port,
        debug=False,
        threaded=True
    )