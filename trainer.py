import os
import cv2
import numpy as np

# ===============================
# Dataset Path
# ===============================

DATASET_PATH = os.path.join(
    os.getcwd(),
    "Dataset"
)

# ===============================
# Read Dataset Images
# ===============================

def get_images_and_labels():

    image_paths = [
        os.path.join(DATASET_PATH, file_name)
        for file_name in os.listdir(DATASET_PATH)
    ]

    face_samples = []
    student_ids = []

    for image_path in image_paths:

        gray_image = cv2.imread(
            image_path,
            cv2.IMREAD_GRAYSCALE
        )

        file_name = os.path.basename(image_path)

        student_id = int(file_name.split("_")[0])

        face_samples.append(gray_image)
        student_ids.append(student_id)

        print(f"Image : {file_name}")
        print(f"Student ID : {student_id}")

    return face_samples, student_ids
# ===============================
# Train Face Recognizer
# ===============================

def train_model():

    faces, ids = get_images_and_labels()

    recognizer = cv2.face.LBPHFaceRecognizer_create()

    recognizer.train(
        faces,
        np.array(ids)
    )

    trainer_folder = os.path.join(
        os.getcwd(),
        "Trainer"
    )

    if not os.path.exists(trainer_folder):
        os.makedirs(trainer_folder)

    trainer_file = os.path.join(
        trainer_folder,
        "trainer.yml"
    )

    recognizer.save(trainer_file)

    print("\n===================================")
    print("Face Recognizer Training Completed")
    print("Model Saved Successfully")
    print("===================================")


# ===============================
# Main Function
# ===============================

if __name__ == "__main__":
    train_model()