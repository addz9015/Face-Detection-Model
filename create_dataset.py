import os
import pickle
import mediapipe as mp
import cv2
import tensorflow as tf
import logging
import matplotlib.pyplot as plt

# Suppress TensorFlow warnings
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
tf.get_logger().setLevel('ERROR')  # Reduce TensorFlow logs

# Suppress other logs
logging.getLogger("absl").setLevel(logging.ERROR)

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=True, min_detection_confidence=0.3)

# Define dataset directory correctly
DATA_DIR = r"C:\Bio\data"

# Check if dataset directory exists
if not os.path.exists(DATA_DIR):
    print(f"Error: Dataset directory '{DATA_DIR}' not found.")
    exit()

data = []
labels = []

# Process each class folder
for dir_ in os.listdir(DATA_DIR):
    class_path = os.path.join(DATA_DIR, dir_)

    if not os.path.isdir(class_path):  # Skip non-directory files
        continue

    for img_path in os.listdir(class_path):
        img_full_path = os.path.join(class_path, img_path)

        # Read image safely
        img = cv2.imread(img_full_path)
        if img is None:
            print(f"Warning: Could not read image {img_full_path}. Skipping...")
            continue

        # Ensure square image (fixes MediaPipe NORM_RECT warning)
        size = max(img.shape[:2])  # Get max dimension
        img = cv2.resize(img, (size, size))  # Resize to square

        # Convert to RGB and optimize for MediaPipe
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img_rgb.flags.writeable = False  # Optimize for processing

        # Process hand landmarks
        results = hands.process(img_rgb)
        if results.multi_hand_landmarks:
            data_aux = []
            x_ = []
            y_ = []

            for hand_landmarks in results.multi_hand_landmarks:
                for i in range(len(hand_landmarks.landmark)):
                    x_.append(hand_landmarks.landmark[i].x)
                    y_.append(hand_landmarks.landmark[i].y)

                # Normalize landmark positions
                for i in range(len(hand_landmarks.landmark)):
                    x = hand_landmarks.landmark[i].x
                    y = hand_landmarks.landmark[i].y
                    data_aux.append(x - min(x_))
                    data_aux.append(y - min(y_))

            data.append(data_aux)
            labels.append(dir_)

            # 🔹 **Matplotlib Visualization (Show the Hand Landmarks)**
            plt.figure(figsize=(5, 5))
            plt.imshow(img_rgb)
            plt.axis("off")  # Hide axes
            for hand_landmarks in results.multi_hand_landmarks:
                for i in range(len(hand_landmarks.landmark)):
                    plt.scatter(
                        hand_landmarks.landmark[i].x * size, 
                        hand_landmarks.landmark[i].y * size, 
                        c="red", s=10
                    )
            plt.title(f"Hand Landmark Detection - Class {dir_}")
            plt.show()  # Show the image with landmarks

# Save dataset
with open("data.pickle", "wb") as f:
    pickle.dump({"data": data, "labels": labels}, f)

print("✅ Dataset successfully saved to 'data.pickle' with Matplotlib visualization!")
