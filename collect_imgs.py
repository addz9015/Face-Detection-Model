import os
import cv2

# Function to find an available camera index
def find_camera_index(max_index=5):
    for i in range(max_index):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            cap.release()
            return i
    return None  # No available camera found

# Find the correct camera index
camera_index = find_camera_index()
if camera_index is None:
    print("Error: No available camera found.")
    exit()

# Open the camera
cap = cv2.VideoCapture(camera_index)

# Set camera resolution (optional but improves capture quality)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# Check if the camera is opened successfully
if not cap.isOpened():
    print("Error: Could not open the camera.")
    exit()

# Define the dataset directory
DATA_DIR = './data'
os.makedirs(DATA_DIR, exist_ok=True)

number_of_classes = 3
dataset_size = 100

for j in range(number_of_classes):
    class_dir = os.path.join(DATA_DIR, str(j))
    os.makedirs(class_dir, exist_ok=True)

    print(f'Collecting data for class {j}')

    # Wait for user to start collecting data
    while True:
        ret, frame = cap.read()

        if not ret or frame is None:
            print("Error: Could not read frame. Skipping...")
            continue  # Skip this iteration if frame is invalid

        cv2.putText(frame, 'Ready? Press "Q" ! :)', (100, 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 255, 0), 3, cv2.LINE_AA)
        cv2.imshow('frame', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break  # Start collecting data when 'Q' is pressed

    counter = 0
    while counter < dataset_size:
        ret, frame = cap.read()

        if not ret or frame is None:
            print("Warning: Skipping empty frame.")
            continue  # Skip saving empty frames

        cv2.imshow('frame', frame)
        cv2.waitKey(1)

        # Save the captured frame
        img_path = os.path.join(class_dir, f'{counter}.jpg')
        cv2.imwrite(img_path, frame)

        counter += 1

cap.release()
cv2.destroyAllWindows()
