import cv2
import os

# ==========================
# Load Haar Cascade XML File
# ==========================

cascade_path = os.path.join(
    os.getcwd(),
    "haarcascade",
    "haarcascade_frontalface_default.xml"
)

print("Cascade Path :", cascade_path)
print("File Exists  :", os.path.exists(cascade_path))

face_cascade = cv2.CascadeClassifier(cascade_path)

if face_cascade.empty():
    print("❌ Haar Cascade XML load aagala!")
    exit()

print("✅ Haar Cascade Loaded Successfully!")

# ==========================
# Open Camera
# ==========================

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("❌ Camera open aagala!")
    exit()

print("✅ Camera Started Successfully!")

# ==========================
# Face Detection
# ==========================

while True:

    success, frame = camera.read()

    if not success:
        print("❌ Frame read panna mudiyala.")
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

    cv2.imshow("Face Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# ==========================
# Release Camera
# ==========================

camera.release()
cv2.destroyAllWindows()