import cv2
import mysql.connector
from datetime import datetime


# =========================================================
# LOAD TRAINED MODEL
# =========================================================

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read("Trainer/trainer.yml")


# =========================================================
# LOAD HAAR CASCADE
# =========================================================

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)


# =========================================================
# DATABASE CONNECTION
# =========================================================

connection = mysql.connector.connect(
    host="127.0.0.1",
    user="root",
    password="",
    database="face_attendance_db"
)

cursor = connection.cursor(
    dictionary=True,
    buffered=True
)


# =========================================================
# DRAW CORNER FACE BOX
# =========================================================

def draw_corner_box(frame, x, y, w, h, color):

    length = 25
    thickness = 3

    # Top Left
    cv2.line(frame, (x, y), (x + length, y), color, thickness)
    cv2.line(frame, (x, y), (x, y + length), color, thickness)

    # Top Right
    cv2.line(
        frame,
        (x + w, y),
        (x + w - length, y),
        color,
        thickness
    )

    cv2.line(
        frame,
        (x + w, y),
        (x + w, y + length),
        color,
        thickness
    )

    # Bottom Left
    cv2.line(
        frame,
        (x, y + h),
        (x + length, y + h),
        color,
        thickness
    )

    cv2.line(
        frame,
        (x, y + h),
        (x, y + h - length),
        color,
        thickness
    )

    # Bottom Right
    cv2.line(
        frame,
        (x + w, y + h),
        (x + w - length, y + h),
        color,
        thickness
    )

    cv2.line(
        frame,
        (x + w, y + h),
        (x + w, y + h - length),
        color,
        thickness
    )


# =========================================================
# RECOGNIZE FACE
# =========================================================

def recognize_face():

    cam = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not cam.isOpened():

        print("Camera could not be opened.")

        return


    window_name = "Face Recognition Attendance"

    cv2.namedWindow(
        window_name,
        cv2.WINDOW_NORMAL
    )

    cv2.resizeWindow(
        window_name,
        1000,
        700
    )


    while True:

        ret, frame = cam.read()

        if not ret:

            print("Unable to read camera.")

            break


        # Flip camera for natural display

        frame = cv2.flip(frame, 1)


        # Get current date and time

        now = datetime.now()

        today = now.strftime("%Y-%m-%d")

        current_time = now.strftime("%H:%M:%S")


        # =================================================
        # HEADER
        # =================================================

        cv2.rectangle(
            frame,
            (0, 0),
            (frame.shape[1], 75),
            (35, 35, 35),
            -1
        )


        cv2.putText(
            frame,
            "FACE RECOGNITION ATTENDANCE",
            (25, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.85,
            (255, 255, 255),
            2,
            cv2.LINE_AA
        )


        cv2.putText(
            frame,
            "Date: " + today,
            (25, 62),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (200, 200, 200),
            1,
            cv2.LINE_AA
        )


        # Time on right side

        time_text = current_time

        time_size = cv2.getTextSize(
            time_text,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            2
        )[0]

        cv2.putText(
            frame,
            time_text,
            (
                frame.shape[1] - time_size[0] - 25,
                45
            ),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (255, 255, 255),
            2,
            cv2.LINE_AA
        )


        # =================================================
        # FACE DETECTION
        # =================================================

        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )


        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.3,
            minNeighbors=5,
            minSize=(100, 100)
        )


        # Default message

        bottom_message = "Looking for face..."

        bottom_color = (200, 200, 200)


        # =================================================
        # PROCESS EACH FACE
        # =================================================

        for (x, y, w, h) in faces:


            student_id, confidence = recognizer.predict(
                gray[y:y+h, x:x+w]
            )


            name = "UNKNOWN"

            status = ""

            box_color = (0, 0, 255)

            newly_marked = False


            # =================================================
            # FACE RECOGNIZED
            # =================================================

            if confidence < 70:


                cursor.execute(
                    """
                    SELECT *
                    FROM students
                    WHERE student_id=%s
                    """,
                    (student_id,)
                )


                student = cursor.fetchone()


                if student:


                    name = student["student_name"]


                    # =========================================
                    # ATTENDANCE STATUS
                    # =========================================

                    if now.hour < 9:

                        status = "Present"


                    elif now.hour == 9:

                        if now.minute <= 45:

                            status = "Present"

                        else:

                            status = "Late"


                    elif now.hour == 10:

                        if now.minute == 0:

                            status = "Late"

                        else:

                            status = "Attendance Closed"


                    else:

                        status = "Attendance Closed"


                    # =========================================
                    # CHECK DUPLICATE
                    # =========================================

                    cursor.execute(
                        """
                        SELECT *
                        FROM attendance
                        WHERE student_id=%s
                        AND attendance_date=%s
                        """,
                        (
                            student_id,
                            today
                        )
                    )


                    already_marked = cursor.fetchone()


                    # =========================================
                    # INSERT ATTENDANCE
                    # =========================================

                    if not already_marked:

                        if status != "Attendance Closed":


                            cursor.execute(
                                """
                                INSERT INTO attendance
                                (
                                    student_id,
                                    attendance_date,
                                    attendance_time,
                                    status,
                                    mode
                                )
                                VALUES (%s,%s,%s,%s,%s)
                                """,
                                (
                                    student_id,
                                    today,
                                    current_time,
                                    status,
                                    "Face"
                                )
                            )


                            connection.commit()


                            newly_marked = True


                    # =========================================
                    # BOX COLOR
                    # =========================================

                    if status == "Present":

                        box_color = (0, 200, 0)

                        bottom_message = "Attendance: PRESENT"

                        bottom_color = (0, 200, 0)


                    elif status == "Late":

                        box_color = (0, 165, 255)

                        bottom_message = "Attendance: LATE"

                        bottom_color = (0, 165, 255)


                    elif status == "Attendance Closed":

                        box_color = (0, 0, 255)

                        bottom_message = "Attendance Closed"

                        bottom_color = (0, 0, 255)


                    # =========================================
                    # DUPLICATE ATTENDANCE
                    # =========================================

                    if already_marked:

                        bottom_message = "Attendance Already Marked"

                        bottom_color = (255, 200, 0)


            # =================================================
            # UNKNOWN FACE
            # =================================================

            else:

                name = "UNKNOWN"

                status = "Face Not Recognized"

                box_color = (0, 0, 255)

                bottom_message = "Face Not Recognized"

                bottom_color = (0, 0, 255)


            # =================================================
            # DRAW FACE CORNER BOX
            # =================================================

            draw_corner_box(
                frame,
                x,
                y,
                w,
                h,
                box_color
            )


            # =================================================
            # NAME LABEL BACKGROUND
            # =================================================

            label_text = name.upper()


            label_size = cv2.getTextSize(
                label_text,
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                2
            )[0]


            label_width = label_size[0] + 30

            label_height = 42


            label_x = x

            label_y = y - label_height - 8


            # If label goes above screen

            if label_y < 80:

                label_y = y + h + 8


            cv2.rectangle(
                frame,
                (
                    label_x,
                    label_y
                ),
                (
                    label_x + label_width,
                    label_y + label_height
                ),
                box_color,
                -1
            )


            cv2.putText(
                frame,
                label_text,
                (
                    label_x + 15,
                    label_y + 28
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (255, 255, 255),
                2,
                cv2.LINE_AA
            )


            # =================================================
            # STATUS BELOW FACE
            # =================================================

            if status:

                status_text = status.upper()


                cv2.putText(
                    frame,
                    status_text,
                    (
                        x,
                        y + h + 30
                    ),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    box_color,
                    2,
                    cv2.LINE_AA
                )


        # =================================================
        # BOTTOM STATUS BAR
        # =================================================

        cv2.rectangle(
            frame,
            (
                0,
                frame.shape[0] - 55
            ),
            (
                frame.shape[1],
                frame.shape[0]
            ),
            (35, 35, 35),
            -1
        )


        cv2.putText(
            frame,
            bottom_message,
            (25, frame.shape[0] - 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            bottom_color,
            2,
            cv2.LINE_AA
        )


        # Q instruction

        cv2.putText(
            frame,
            "Press Q to stop",
            (
                frame.shape[1] - 170,
                frame.shape[0] - 20
            ),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (200, 200, 200),
            1,
            cv2.LINE_AA
        )


        # =================================================
        # SHOW WINDOW
        # =================================================

        cv2.imshow(
            window_name,
            frame
        )


        # =================================================
        # QUIT
        # =================================================

        if cv2.waitKey(1) & 0xFF == ord("q"):

            break


    # =====================================================
    # RELEASE
    # =====================================================

    cam.release()

    cv2.destroyAllWindows()

    cursor.close()

    connection.close()


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    recognize_face()