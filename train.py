import os
import cv2
import mediapipe as mp
import numpy as np
from sklearn.model_selection import train_test_split
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping

# =========================
# MEDIAPIPE
# =========================
mp_hands = mp.solutions.hands

hands = mp_hands.Hands(
    static_image_mode=True,
    max_num_hands=1,
    min_detection_confidence=0.5
)

# =========================
# DATASET PATH
# =========================
DATASET_PATH = "Hand gesture"

labels = os.listdir(DATASET_PATH)

X = []
y = []

# =========================
# EXTRACT LANDMARKS
# =========================
for label_index, label in enumerate(labels):

    folder = os.path.join(DATASET_PATH, label)

    if not os.path.isdir(folder):
        continue

    print("Loading:", label)

    for image_name in os.listdir(folder):

        image_path = os.path.join(folder, image_name)

        image = cv2.imread(image_path)

        if image is None:
            continue

        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        result = hands.process(rgb)

        if result.multi_hand_landmarks:

            hand_landmarks = result.multi_hand_landmarks[0]

            landmarks = []

            for lm in hand_landmarks.landmark:
                landmarks.append(lm.x)
                landmarks.append(lm.y)
                landmarks.append(lm.z)

            X.append(landmarks)
            y.append(label_index)

# =========================
# NUMPY
# =========================
X = np.array(X)
y = np.array(y)

print("Dataset Shape:", X.shape)

# =========================
# TRAIN TEST SPLIT
# =========================
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)

# =========================
# ONE HOT
# =========================
y_train = to_categorical(y_train)
y_test = to_categorical(y_test)

# =========================
# MODEL
# =========================
model = Sequential([
    Dense(128, activation='relu', input_shape=(63,)),
    Dropout(0.3),

    Dense(64, activation='relu'),
    Dropout(0.3),

    Dense(64, activation='relu'),

    Dense(len(labels), activation='softmax')
])

# =========================
# COMPILE
# =========================
model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# =========================
# EARLY STOPPING
# =========================
early_stop = EarlyStopping(
    monitor='val_accuracy',
    patience=5,
    restore_best_weights=True
)

# =========================
# TRAIN
# =========================
history = model.fit(
    X_train,
    y_train,
    validation_data=(X_test, y_test),
    epochs=20,
    batch_size=128,
    callbacks=[early_stop]
)

# =========================
# SAVE MODEL
# =========================
model.save("best_hand_model.h5")

# =========================
# EVALUATE
# =========================
loss, acc = model.evaluate(X_test, y_test)

print("\nFinal Accuracy:", acc * 100)

# =========================
# SAVE LABELS
# =========================
with open("labels.txt", "w") as f:
    for label in labels:
        f.write(label + "\n")

print("Model Saved Successfully")