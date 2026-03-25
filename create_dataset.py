import argparse
import logging
import os
import pickle
from pathlib import Path

os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"

import cv2
import matplotlib.pyplot as plt
import mediapipe as mp
import tensorflow as tf


tf.get_logger().setLevel("ERROR")
logging.getLogger("absl").setLevel(logging.ERROR)


def parse_args():
    parser = argparse.ArgumentParser(description="Create a landmark dataset from hand images.")
    parser.add_argument(
        "--data-dir",
        default=Path(__file__).resolve().parent / "data",
        type=Path,
        help="Directory containing one subfolder per class.",
    )
    parser.add_argument(
        "--output",
        default=Path(__file__).resolve().parent / "data.pickle",
        type=Path,
        help="Path to the output pickle file.",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Display landmark previews while processing images.",
    )
    return parser.parse_args()


def show_preview(image_rgb, results, image_size, class_name):
    plt.figure(figsize=(5, 5))
    plt.imshow(image_rgb)
    plt.axis("off")
    for hand_landmarks in results.multi_hand_landmarks:
        for landmark in hand_landmarks.landmark:
            plt.scatter(landmark.x * image_size, landmark.y * image_size, c="red", s=10)
    plt.title(f"Hand Landmark Detection - Class {class_name}")
    plt.show()
    plt.close()


def build_dataset(data_dir, preview):
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(static_image_mode=True, min_detection_confidence=0.3)
    data = []
    labels = []

    for class_dir in sorted(data_dir.iterdir()):
        if not class_dir.is_dir():
            continue

        for image_path in sorted(class_dir.iterdir()):
            img = cv2.imread(str(image_path))
            if img is None:
                print(f"Warning: Could not read image {image_path}. Skipping...")
                continue

            image_size = max(img.shape[:2])
            img = cv2.resize(img, (image_size, image_size))
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img_rgb.flags.writeable = False

            results = hands.process(img_rgb)
            if not results.multi_hand_landmarks:
                continue

            data_aux = []
            x_coords = []
            y_coords = []

            for hand_landmarks in results.multi_hand_landmarks:
                for landmark in hand_landmarks.landmark:
                    x_coords.append(landmark.x)
                    y_coords.append(landmark.y)

                min_x = min(x_coords)
                min_y = min(y_coords)
                for landmark in hand_landmarks.landmark:
                    data_aux.append(landmark.x - min_x)
                    data_aux.append(landmark.y - min_y)

            data.append(data_aux)
            labels.append(class_dir.name)

            if preview:
                show_preview(img_rgb, results, image_size, class_dir.name)

    hands.close()
    return data, labels


def main():
    args = parse_args()
    data_dir = args.data_dir.resolve()
    output_path = args.output.resolve()

    if not data_dir.exists():
        raise FileNotFoundError(f"Dataset directory '{data_dir}' not found.")

    data, labels = build_dataset(data_dir, args.preview)
    with open(output_path, "wb") as file_obj:
        pickle.dump({"data": data, "labels": labels}, file_obj)

    print(f"Saved {len(data)} samples to '{output_path}'.")


if __name__ == "__main__":
    main()
