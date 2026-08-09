from flask import Flask, render_template, request, redirect, url_for, session
from database.db import connection, cursor
from camera import capture_faces
from openpyxl import Workbook
from flask import send_file
import os
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
import threading
import subprocess
import sys
attendance_running = False
session_start_time = None

print("Step 1 - Imports completed")

app = Flask(__name__)
print("Step 2 - Flask created")

app.secret_key = "face_attendance_secret_key"
print("Step 3 - Secret key set")
app = Flask(__name__)
app.secret_key = "face_attendance_secret_key"


# Home Page
@app.route("/")
def home():
    if connection.is_connected():
        return render_template("login.html")
    else:
        return "<h1>Database Connection Failed!</h1>"


# Login
@app.route("/login", methods=["POST"])
def login():

    username = request.form["username"]
    password = request.form["password"]

    # Strong password validation
    import re

    strong_password = (
        len(password) >= 8
        and re.search(r"[A-Z]", password)
        and re.search(r"[a-z]", password)
        and re.search(r"[0-9]", password)
        and re.search(r"[^A-Za-z0-9]", password)
    )

    if not strong_password:

        return """
        <script>
            alert("Password must contain at least 8 characters, "
                  + "one uppercase, one lowercase, one number "
                  + "and one special character.");
            window.history.back();
        </script>
        """

    query = """
        SELECT *
        FROM admin
        WHERE username=%s
        AND password=%s
    """

    cursor.execute(query, (username, password))

    admin = cursor.fetchone()

    if admin:

        session["admin"] = username

        return redirect(url_for("dashboard"))

    else:

        return """
        <script>
            alert("Invalid Username or Password!");
            window.history.back();
        </script>
        """


# Dashboard
@app.route("/dashboard")
def dashboard():

    if "admin" not in session:
        return redirect(url_for("home"))

    # Total Students
    cursor.execute("SELECT COUNT(*) AS total FROM students")
    total_students = cursor.fetchone()["total"]

    # Present Today
    cursor.execute("""
SELECT COUNT(DISTINCT student_id) AS present
FROM attendance
WHERE attendance_date = CURDATE()
AND status IN ('Present','Late')
""")
    present_today = cursor.fetchone()["present"]

    # Absent Today
    absent_today = total_students - present_today
    # Late Today
    today = datetime.now().strftime("%Y-%m-%d")

    cursor.execute("""
           SELECT COUNT(*) AS total
           FROM attendance
           WHERE attendance_date=%s
           AND status='Late'
           """, (today,))

    late_today = cursor.fetchone()["total"]

       
    # Total Records
    cursor.execute("SELECT COUNT(*) AS total FROM attendance")
    total_records = cursor.fetchone()["total"]

    # Attendance Percentage
    if total_students > 0:
        attendance_percentage = round((present_today / total_students) * 100, 2)
    else:
        attendance_percentage = 0

    return render_template(
    "dashboard.html",
    total_students=total_students,
    present_today=present_today,
    absent_today=absent_today,
    total_records=total_records,
    attendance_percentage=attendance_percentage,
    attendance_running=attendance_running,
    late_today=late_today
)
@app.route("/add_student")
def add_student():

    if "admin" not in session:
        return redirect(url_for("home"))

    return render_template("add_student.html")
@app.route("/save_student", methods=["POST"])
def save_student():

    if "admin" not in session:
        return redirect(url_for("home"))

    roll_no = request.form["roll_no"]
    student_name = request.form["student_name"]
    department = request.form["department"]
    year = request.form["year"]
    gender = request.form["gender"]
    email = request.form["email"]
    phone = request.form["phone"]

    query = """
    INSERT INTO students
    (roll_no, student_name, department, year, gender, email, phone)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """

    values = (
        roll_no,
        student_name,
        department,
        year,
        gender,
        email,
        phone
    )

    cursor.execute(query, values)
    connection.commit()

    return "Student Saved Successfully!"
@app.route("/students")
def students():

    if "admin" not in session:
        return redirect(url_for("home"))

    search = request.args.get("search")

    if search:

        query = """
        SELECT * FROM students
        WHERE roll_no LIKE %s
        OR student_name LIKE %s
        """

        value = ("%" + search + "%", "%" + search + "%")

        cursor.execute(query, value)

    else:

        query = "SELECT * FROM students"

        cursor.execute(query)

    students = cursor.fetchall()

    return render_template("students.html", students=students)
@app.route("/edit_student/<int:student_id>")
def edit_student(student_id):

    if "admin" not in session:
        return redirect(url_for("home"))

    query = "SELECT * FROM students WHERE student_id=%s"
    cursor.execute(query, (student_id,))

    student = cursor.fetchone()

    return render_template("edit_student.html", student=student)
@app.route("/update_student", methods=["POST"])
def update_student():

    if "admin" not in session:
        return redirect(url_for("home"))

    student_id = request.form["student_id"]
    roll_no = request.form["roll_no"]
    student_name = request.form["student_name"]
    department = request.form["department"]
    year = request.form["year"]
    gender = request.form["gender"]
    email = request.form["email"]
    phone = request.form["phone"]

    query = """
    UPDATE students
    SET roll_no=%s,
        student_name=%s,
        department=%s,
        year=%s,
        gender=%s,
        email=%s,
        phone=%s
    WHERE student_id=%s
    """

    values = (
        roll_no,
        student_name,
        department,
        year,
        gender,
        email,
        phone,
        student_id
    )

    cursor.execute(query, values)
    connection.commit()

    return redirect(url_for("students"))
@app.route("/delete_student/<int:student_id>")
def delete_student(student_id):

    if "admin" not in session:
        return redirect(url_for("home"))

    query = "DELETE FROM students WHERE student_id=%s"

    cursor.execute(query, (student_id,))
    connection.commit()


    return redirect(url_for("students"))
@app.route("/student_profile/<int:student_id>")
def student_profile(student_id):

    if "admin" not in session:
        return redirect(url_for("home"))

    cursor.execute("""
        SELECT *
        FROM students
        WHERE student_id=%s
    """, (student_id,))

    student = cursor.fetchone()

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM attendance
        WHERE student_id=%s
    """, (student_id,))

    total_attendance = cursor.fetchone()["total"]
    cursor.execute("""
     SELECT attendance_date,
     attendance_time,
     status,
     mode
     FROM attendance
     WHERE student_id=%s
     ORDER BY attendance_date DESC,
     attendance_time DESC
      """, (student_id,))

    attendance_history = cursor.fetchall()

    return render_template(
        "student_profile.html",
        student=student,
        total_attendance=total_attendance,
        attendance_history=attendance_history
        
    )
@app.route("/capture_face/<int:student_id>")
def capture_face(student_id):

    if "admin" not in session:
        return redirect(url_for("home"))

    query = "SELECT * FROM students WHERE student_id=%s"

    cursor.execute(query, (student_id,))

    student = cursor.fetchone()

    return render_template(
        "capture_face.html",
        student=student
    )
@app.route("/start_capture/<int:student_id>")
def start_capture(student_id):

    if "admin" not in session:
        return redirect(url_for("home"))

    capture_faces(student_id)

    return redirect(url_for("students"))
@app.route("/attendance")
def attendance():

    if "admin" not in session:
        return redirect(url_for("home"))

    search = request.args.get("search")
    attendance_date = request.args.get("attendance_date")
    status = request.args.get("status")

    query = """
    SELECT
        attendance.attendance_id,
        students.roll_no,
        students.student_name,
        students.department,
        attendance.attendance_date,
        attendance.attendance_time,
        attendance.status
    FROM attendance
    INNER JOIN students
    ON attendance.student_id = students.student_id
    WHERE 1=1
    """

    values = []

    if search:
        query += """
        AND (
            students.student_name LIKE %s
            OR students.roll_no LIKE %s
        )
        """
        values.extend([
            "%" + search + "%",
            "%" + search + "%"
        ])

    if attendance_date:
        query += " AND attendance.attendance_date = %s"
        values.append(attendance_date)

    query += """
    ORDER BY attendance.attendance_date DESC,
             attendance.attendance_time DESC
    """

    cursor.execute(query, tuple(values))
    records = cursor.fetchall()
    if status:

     query += " AND attendance.status=%s"

    values.append(status)

    # Dashboard Statistics
    cursor.execute("SELECT COUNT(*) AS total_students FROM students")
    total_students = cursor.fetchone()["total_students"]

    cursor.execute("""
        SELECT COUNT(*) AS present_today
        FROM attendance
        WHERE attendance_date = CURDATE()
    """)
    present_today = cursor.fetchone()["present_today"]

    cursor.execute("""
        SELECT COUNT(*) AS total_records
        FROM attendance
    """)
    total_records = cursor.fetchone()["total_records"]

    absent_today = total_students - present_today

    return render_template(
        "attendance.html",
        records=records,
        total_students=total_students,
        present_today=present_today,
        absent_today=absent_today,
        total_records=total_records
    )

@app.route("/export_excel")
def export_excel():

    if "admin" not in session:
        return redirect(url_for("home"))

    search = request.args.get("search", "")
    attendance_date = request.args.get("attendance_date", "")

    query = """
    SELECT
        students.roll_no,
        students.student_name,
        students.department,
        attendance.attendance_date,
        attendance.attendance_time,
        attendance.status
    FROM attendance
    INNER JOIN students
    ON attendance.student_id = students.student_id
    WHERE 1=1
    """

    values = []

    if search:
        query += """
        AND (
            students.student_name LIKE %s
            OR students.roll_no LIKE %s
        )
        """
        values.extend([f"%{search}%", f"%{search}%"])

    if attendance_date:
        query += " AND attendance.attendance_date = %s"
        values.append(attendance_date)

    query += """
    ORDER BY attendance.attendance_date DESC,
             attendance.attendance_time DESC
    """

    cursor.execute(query, tuple(values))
    records = cursor.fetchall()

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Attendance Report"

    sheet.append([
        "Roll No",
        "Student Name",
        "Department",
        "Date",
        "Time",
        "Status"
    ])

    for row in records:
        sheet.append([
            row["roll_no"],
            row["student_name"],
            row["department"],
            str(row["attendance_date"]),
            str(row["attendance_time"]),
            row["status"]
        ])

    if not os.path.exists("reports"):
        os.makedirs("reports")

    filename = f"Attendance_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    filepath = os.path.join("reports", filename)

    workbook.save(filepath)

    return send_file(filepath, as_attachment=True)
@app.route("/export_pdf")
def export_pdf():

    if "admin" not in session:
        return redirect(url_for("home"))

    query = """
    SELECT
        students.roll_no,
        students.student_name,
        students.department,
        attendance.attendance_date,
        attendance.attendance_time,
        attendance.status
    FROM attendance
    INNER JOIN students
    ON attendance.student_id = students.student_id
    ORDER BY attendance.attendance_date DESC,
             attendance.attendance_time DESC
    """

    cursor.execute(query)
    records = cursor.fetchall()

    if not os.path.exists("reports"):
        os.makedirs("reports")

    filename = f"Attendance_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join("reports", filename)

    pdf = SimpleDocTemplate(filepath, pagesize=A4)

    data = [[
        "Roll No",
        "Student Name",
        "Department",
        "Date",
        "Time",
        "Status"
    ]]

    for row in records:
        data.append([
            row["roll_no"],
            row["student_name"],
            row["department"],
            str(row["attendance_date"]),
            str(row["attendance_time"]),
            row["status"]
        ])

    table = Table(data)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.blue),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("BACKGROUND", (0,1), (-1,-1), colors.beige),
        ("ALIGN", (0,0), (-1,-1), "CENTER"),
        ("BOTTOMPADDING", (0,0), (-1,0), 10),
    ]))

    pdf.build([table])

    return send_file(filepath, as_attachment=True)
attendance_running = False


attendance_running = False
attendance_thread = None
@app.route("/start_attendance")
def start_attendance():

    global attendance_running, session_start_time

    if "admin" not in session:
        return redirect(url_for("home"))

    if not attendance_running:

        attendance_running = True
        session_start_time = datetime.now().strftime("%I:%M %p")

        import subprocess
        import sys

        subprocess.Popen([sys.executable, "recognizer.py"])

    return redirect(url_for("dashboard"))
@app.route("/stop_attendance")
def stop_attendance():

    global attendance_running

    if "admin" not in session:
        return redirect(url_for("home"))

    attendance_running = False

    return redirect(url_for("dashboard"))

@app.route("/manual_attendance")
def manual_attendance():

    if "admin" not in session:
        return redirect(url_for("home"))

    cursor.execute("""
        SELECT student_id, roll_no, student_name
        FROM students
        ORDER BY student_name
    """)

    students = cursor.fetchall()

    return render_template(
        "manual_attendance.html",
        students=students
    )

@app.route("/save_manual_attendance", methods=["POST"])
def save_manual_attendance():

    if "admin" not in session:
        return redirect(url_for("home"))

    student_id = request.form["student_id"]
    reason = request.form["reason"]
    mode = request.form["mode"]

    today = datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.now().strftime("%H:%M:%S")

    # Check Duplicate Attendance
    cursor.execute("""
        SELECT *
        FROM attendance
        WHERE student_id=%s
        AND attendance_date=%s
    """, (student_id, today))

    already_marked = cursor.fetchone()

    if already_marked:
        return "<h2>Attendance already marked for today!</h2>"

    # Save Attendance
    cursor.execute("""
        INSERT INTO attendance
        (student_id, attendance_date, attendance_time,
         status, mode, reason, face_verified)
        VALUES (%s,%s,%s,%s,%s,%s,%s)
    """, (
        student_id,
        today,
        current_time,
        "Present",
        mode,
        reason,
        "No"
    ))

    connection.commit()

    return redirect(url_for("attendance"))
@app.route("/student_analytics/<int:student_id>")
def student_analytics(student_id):

    if "admin" not in session:
        return redirect(url_for("home"))

    # Student Details
    cursor.execute("""
        SELECT *
        FROM students
        WHERE student_id=%s
    """, (student_id,))

    student = cursor.fetchone()

    if not student:
        return "Student Not Found"

    # Present Count
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM attendance
        WHERE student_id=%s
        AND status='Present'
    """, (student_id,))
    present = cursor.fetchone()["total"]

    # Late Count
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM attendance
        WHERE student_id=%s
        AND status='Late'
    """, (student_id,))
    late = cursor.fetchone()["total"]

    # Manual Attendance
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM attendance
        WHERE student_id=%s
        AND mode='Manual'
    """, (student_id,))
    manual = cursor.fetchone()["total"]

    # Total Attendance
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM attendance
        WHERE student_id=%s
    """, (student_id,))
    total = cursor.fetchone()["total"]

    # Last Attendance
    cursor.execute("""
        SELECT attendance_date,
               attendance_time
        FROM attendance
        WHERE student_id=%s
        ORDER BY attendance_date DESC,
                 attendance_time DESC
        LIMIT 1
    """, (student_id,))

    last = cursor.fetchone()

    attendance_percentage = 0

    if total > 0:
        attendance_percentage = round(
            ((present + late) / total) * 100,
            2
        )

    return render_template(
        "student_analytics.html",
        student=student,
        present=present,
        late=late,
        manual=manual,
        total=total,
        percentage=attendance_percentage,
        last=last
    )
@app.route("/reports")
def reports():

    if "admin" not in session:
        return redirect(url_for("home"))

    return render_template("reports.html")
@app.route("/analytics")
def analytics():

    if "admin" not in session:
        return redirect(url_for("home"))

    # Total Students
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM students
    """)
    total_students = cursor.fetchone()["total"]

    # Present Today
    cursor.execute("""
        SELECT COUNT(DISTINCT student_id) AS total
        FROM attendance
        WHERE attendance_date = CURDATE()
        AND status = 'Present'
    """)
    present = cursor.fetchone()["total"]

    # Late Today
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM attendance
        WHERE attendance_date = CURDATE()
        AND status = 'Late'
    """)
    late = cursor.fetchone()["total"]

    # Manual Attendance
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM attendance
        WHERE attendance_date = CURDATE()
        AND mode = 'Manual'
    """)
    manual = cursor.fetchone()["total"]

    # Admin Override
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM attendance
        WHERE attendance_date = CURDATE()
        AND mode = 'Admin Override'
    """)
    admin_override = cursor.fetchone()["total"]

    # Total Attendance Records
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM attendance
    """)
    total_records = cursor.fetchone()["total"]

    # Absent Students
    absent = total_students - (present + late)

    if absent < 0:
        absent = 0

    # Attendance Percentage
    if total_students > 0:
        percentage = round(((present + late) / total_students) * 100, 2)
    else:
        percentage = 0

    return render_template(
        "analytics.html",
        total_students=total_students,
        present=present,
        late=late,
        absent=absent,
        percentage=percentage,
        total_records=total_records,
        manual=manual,
        admin_override=admin_override
    )
# Logout
@app.route("/logout")
def logout():

    session.pop("admin", None)

    return redirect(url_for("home"))


# Run Application
if __name__ == "__main__":
    app.run(debug=True)

if __name__ == "__main__":
    print("Step 4 - Starting Flask Server")
    app.run(debug=True)