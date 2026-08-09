import os
import cv2


# ===============================
# Haar Cascade XML Path
# ===============================

CASCADE_PATH = os.path.join(
    os.getcwd(),
    "haarcascade",
    "haarcascade_frontalface_default.xml"
)

# ===============================
# Dataset Folder Path
# ===============================

DATASET_PATH = os.path.join(
    os.getcwd(),
    "Dataset"
)

# Create Dataset folder automatically
if not os.path.exists(DATASET_PATH):
    os.makedirs(DATASET_PATH)


# ===============================
# Capture Faces Function
# ===============================

def capture_faces(student_id):

    # Load Haar Cascade
    face_cascade = cv2.CascadeClassifier(CASCADE_PATH)

    if face_cascade.empty():
        print("❌ Haar Cascade XML load aagala!")
        return

    # Open Camera
    camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    image_count = 0

    if not camera.isOpened():
        print("❌ Camera open aagala!")
        return

    while True:

        success, frame = camera.read()

        if not success:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.3,
            minNeighbors=5,
            minSize=(30, 30)
        )

        for (x, y, w, h) in faces:

            cv2.rectangle(
                frame,
                (x, y),
                (x + w, y + h),
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Student ID : {student_id}",
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            image_count += 1

            face = gray[y:y+h, x:x+w]

            file_name = f"{student_id}_{image_count}.jpg"

            file_path = os.path.join(
                DATASET_PATH,
                file_name
            )

            cv2.imwrite(file_path, face)

            cv2.putText(
                frame,
                f"Images : {image_count}/100",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 0, 0),
                2
            )

        cv2.imshow("Capture Face", frame)

        if image_count >= 100:
            break

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()

    print(f"✅ {image_count} images captured successfully.")