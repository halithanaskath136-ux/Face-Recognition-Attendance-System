# Face Recognition Attendance System

A web-based Face Recognition Attendance System developed using Python, Flask, OpenCV, LBPH Face Recognition and MySQL.

##  Project Overview

The Face Recognition Attendance System is designed to automate the process of student attendance using face recognition technology.

The system allows an administrator to manage student information, capture student face images, train the face recognition model, recognize students through a webcam and automatically record attendance.

Attendance records are stored in a MySQL database and can be viewed through reports and analytics.

---

##  Objectives

- Automate student attendance using face recognition.
- Reduce the time required for manual attendance.
- Maintain student information in a structured database.
- Capture and store student face images.
- Recognize registered students using a webcam.
- Prevent duplicate attendance for the same student on the same date.
- Provide manual attendance as a backup option.
- Generate attendance reports.
- Provide attendance analytics.

---

##  Features

###  Admin Login
Secure administrator login to access the system dashboard.

###  Student Management
- Add student
- View student details
- Edit student information
- Delete student
- View student profile

###  Face Capture
Capture multiple face images of registered students using a webcam.

###  Face Recognition
Uses OpenCV Haar Cascade for face detection and LBPH for face recognition.

###  Automatic Attendance
Recognized students can be automatically marked as:

- Present
- Late
- Attendance Closed

###  Manual Attendance
Attendance can also be marked manually when required.

###  Reports
Attendance records can be viewed and exported for reporting purposes.

###  Analytics
Provides overall and student-wise attendance statistics.

---

##  Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| OpenCV | Face detection and image processing |
| LBPH | Face recognition |
| MySQL | Database |
| XAMPP | Local MySQL server |
| HTML | Web page structure |
| CSS | User interface styling |
| JavaScript | Frontend interaction |
| Pandas | Data processing |
| Pillow | Image processing |
| Visual Studio Code | Development environment |

---

##  System Architecture

```text
                ┌─────────────────────┐
                │      Admin/User      │
                └──────────┬──────────┘
                           │
                           ▼
                ┌─────────────────────┐
                │   Flask Web App     │
                │     (Backend)       │
                └───────┬─────┬───────┘
                        │     │
              ┌─────────┘     └─────────┐
              ▼                         ▼
      ┌─────────────────┐       ┌─────────────────┐
      │ OpenCV + LBPH   │       │     MySQL       │
      │ Face Recognition│       │    Database     │
      └────────┬────────┘       └────────┬────────┘
               │                         │
               └────────────┬────────────┘
                            ▼
                  ┌────────────────────┐
                  │ Attendance /       │
                  │ Reports / Analytics│
                  └────────────────────┘



                  System Workflow


Admin Login
     ↓
Add Student
     ↓
Capture Face Images
     ↓
Train Face Recognition Model
     ↓
Start Attendance
     ↓
Detect Face
     ↓
Recognize Student
     ↓
Check Attendance
     ↓
Store Attendance in MySQL
     ↓
Reports & Analytics


                  Project Structure



Face_Recognition_Attendance_System/
│
├── app.py
├── camera.py
├── camera_test.py
├── recognizer.py
├── trainer.py
│
├── database/
│   └── db.py
│
├── haarcascade/
│   └── haarcascade_frontalface_default.xml
│
├── static/
│   └── css/
│       └── style.css
│
├── templates/
│   ├── login.html
│   ├── dashboard.html
│   ├── students.html
│   ├── add_student.html
│   ├── edit_student.html
│   ├── student_profile.html
│   ├── capture_face.html
│   ├── attendance.html
│   ├── manual_attendance.html
│   ├── reports.html
│   ├── analytics.html
│   └── student_analytics.html
│
├── .gitignore
└── README.md


                   Database



The project uses MySQL database:

face_attendance_db

The database stores:

Student details
Attendance date
Attendance time
Attendance status
Attendance mode

The application connects to MySQL using mysql.connector.
Face Recognition Process

The face recognition process follows these steps:

Student face images are captured.
Images are stored in the dataset.
The training module processes the captured images.
LBPH face recognizer is trained.
The trained model is saved locally.
During attendance, the webcam captures live frames.
Haar Cascade detects faces.
LBPH predicts the registered student.
The system checks the attendance record.
Attendance is stored in MySQL.
Attendance Logic

The system uses time-based attendance status.

Before 09:00       → Present

09:00 - 09:45      → Present

After 09:45        → Late

Attendance Closed  → After the configured closing time

The exact attendance rules are implemented in the recognition module.
