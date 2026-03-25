import argparse
import os
import pickle

import cv2
import mediapipe as mp
import numpy as np


DEFAULT_MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.p")
LABELS = {0: "A", 1: "C", 2: "L"}


def parse_args():
    parser = argparse.ArgumentParser(description="Run hand sign inference from a webcam feed.")
    parser.add_argument("--model", default=DEFAULT_MODEL_PATH, help="Path to the trained model pickle.")
    parser.add_argument(
        "--camera-index",
        type=int,
        default=None,
        help="Camera index to use. If omitted, the first available camera is selected.",
    )
    return parser.parse_args()


def find_camera_index(max_index=5):
    for index in range(max_index):
        cap = cv2.VideoCapture(index)
        if cap.isOpened():
            cap.release()
            return index
        cap.release()
    return None


def load_model(model_path):
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file '{model_path}' not found.")

    with open(model_path, "rb") as file_obj:
        model_dict = pickle.load(file_obj)
    return model_dict["model"]


def main():
    args = parse_args()
    model = load_model(args.model)

    camera_index = args.camera_index if args.camera_index is not None else find_camera_index()
    if camera_index is None:
        raise RuntimeError("Could not find an available camera.")

    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        raise RuntimeError(f"Could not access camera index {camera_index}.")

    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils
    mp_drawing_styles = mp.solutions.drawing_styles
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.3,
        min_tracking_confidence=0.3,
    )

    try:
        while True:
            data_aux = []
            x_coords = []
            y_coords = []

            ret, frame = cap.read()
            if not ret or frame is None:
                print("Warning: Failed to capture frame. Skipping...")
                continue

            height, width, _ = frame.shape
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(frame_rgb)

            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    mp_drawing.draw_landmarks(
                        frame,
                        hand_landmarks,
                        mp_hands.HAND_CONNECTIONS,
                        mp_drawing_styles.get_default_hand_landmarks_style(),
                        mp_drawing_styles.get_default_hand_connections_style(),
                    )

                for hand_landmarks in results.multi_hand_landmarks:
                    for landmark in hand_landmarks.landmark:
                        x_coords.append(landmark.x)
                        y_coords.append(landmark.y)

                    min_x = min(x_coords)
                    min_y = min(y_coords)
                    for landmark in hand_landmarks.landmark:
                        data_aux.append(landmark.x - min_x)
                        data_aux.append(landmark.y - min_y)

                x1 = max(int(min(x_coords) * width) - 10, 0)
                y1 = max(int(min(y_coords) * height) - 10, 0)
                x2 = min(int(max(x_coords) * width) + 10, width)
                y2 = min(int(max(y_coords) * height) + 10, height)

                prediction = model.predict([np.asarray(data_aux)])
                predicted_character = LABELS.get(int(prediction[0]), str(prediction[0]))

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 0), 4)
                cv2.putText(
                    frame,
                    predicted_character,
                    (x1, max(y1 - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.3,
                    (0, 0, 0),
                    3,
                    cv2.LINE_AA,
                )

            cv2.imshow("Hand Sign Recognition", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        hands.close()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()