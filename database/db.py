import mysql.connector

try:
    connection = mysql.connector.connect(
        host="127.0.0.1",
        port=3306,
        user="root",
        password="",
        database="face_attendance_db",
        connection_timeout=5
    )

    cursor = connection.cursor(dictionary=True)

    if connection.is_connected():
        print("Database Connected Successfully!")

except mysql.connector.Error as error:
    print("Database Connection Failed!")
    print(error)