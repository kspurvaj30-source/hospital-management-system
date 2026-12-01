"""Create safe fictional data for demonstrating the Hospital Management System."""

from pathlib import Path

import mysql.connector
from werkzeug.security import generate_password_hash

from app import db


def create_schema(connection):
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    cursor = connection.cursor()
    try:
        for statement in schema.split(";"):
            statement = statement.strip()
            if not statement:
                continue
            try:
                cursor.execute(statement)
            except mysql.connector.Error as error:
                # Re-running the setup is safe when a table already exists.
                if error.errno != 1050:
                    raise
    finally:
        cursor.close()


connection = db()
try:
    create_schema(connection)
    cursor = connection.cursor()
    try:
        cursor.execute(
            "ALTER TABLE appointment MODIFY status "
            "ENUM('Pending','Scheduled','Completed','Cancelled') NOT NULL DEFAULT 'Scheduled'"
        )
        departments = [
            (1, "General Medicine", "Block A - Floor 1"),
            (2, "Cardiology", "Block B - Floor 2"),
            (3, "Pediatrics", "Block A - Floor 2"),
            (4, "Orthopedics", "Block C - Floor 1"),
            (5, "Dermatology", "Block C - Floor 2"),
        ]
        cursor.executemany(
            """INSERT INTO department (department_id, name, location) VALUES (%s, %s, %s)
               ON DUPLICATE KEY UPDATE name=VALUES(name), location=VALUES(location)""",
            departments,
        )

        doctors = [
            (1, "Dr. Ananya Rao", "General Physician", "9000000001", 1),
            (2, "Dr. Vikram Shah", "Cardiologist", "9000000002", 2),
            (3, "Dr. Meera Nair", "Pediatrician", "9000000003", 3),
            (4, "Dr. Kiran Das", "Orthopedic Surgeon", "9000000004", 4),
            (5, "Dr. Sneha Iyer", "Dermatologist", "9000000005", 5),
        ]
        cursor.executemany(
            """INSERT INTO doctor (doctor_id, name, specialization, phone, department_id)
               VALUES (%s, %s, %s, %s, %s)
               ON DUPLICATE KEY UPDATE name=VALUES(name), specialization=VALUES(specialization),
               phone=VALUES(phone), department_id=VALUES(department_id)""",
            doctors,
        )

        patients = [
            (1, "Aarav Kumar", "1998-05-14", "Male", "9100000001", "aarav.demo@example.com", "Madanapalle"),
            (2, "Diya Reddy", "2001-09-22", "Female", "9100000002", "diya.demo@example.com", "Tirupati"),
            (3, "Rohan Patel", "2014-02-03", "Male", "9100000003", "rohan.demo@example.com", "Chittoor"),
            (4, "Isha Sharma", "1995-07-18", "Female", "9100000004", "isha.demo@example.com", "Bengaluru"),
            (5, "Arjun Singh", "1989-12-11", "Male", "9100000005", "arjun.demo@example.com", "Kadapa"),
        ]
        cursor.executemany(
            """INSERT INTO patient (patient_id, name, date_of_birth, gender, phone, email, address)
               VALUES (%s, %s, %s, %s, %s, %s, %s)
               ON DUPLICATE KEY UPDATE name=VALUES(name), date_of_birth=VALUES(date_of_birth),
               gender=VALUES(gender), phone=VALUES(phone), email=VALUES(email), address=VALUES(address)""",
            patients,
        )

        appointments = [
            (1, 1, 1, "Pending", "General consultation"),
            (2, 2, 2, "Scheduled", "Cardiac check-up"),
            (3, 3, 3, "Completed", "Pediatric consultation"),
            (4, 4, 4, "Pending", "Knee pain consultation"),
            (5, 5, 5, "Completed", "Skin examination"),
        ]
        cursor.executemany(
            """INSERT INTO appointment (appointment_id, patient_id, doctor_id, appointment_at, status, notes)
               VALUES (%s, %s, %s, CONCAT(CURDATE(), ' 10:00:00'), %s, %s)
               ON DUPLICATE KEY UPDATE patient_id=VALUES(patient_id), doctor_id=VALUES(doctor_id),
               appointment_at=VALUES(appointment_at), status=VALUES(status), notes=VALUES(notes)""",
            appointments,
        )

        admissions = [
            (1, 1, 1, "General Ward 1"),
            (2, 2, 2, "Cardiac Ward 2"),
            (3, 3, 3, "Pediatric Ward 1"),
            (4, 4, 4, "Ortho Ward 3"),
            (5, 5, 5, "Skin Care Ward 1"),
        ]
        cursor.executemany(
            """INSERT INTO admission (admission_id, patient_id, doctor_id, ward, admitted_at, status)
               VALUES (%s, %s, %s, %s, NOW(), 'Admitted')
               ON DUPLICATE KEY UPDATE ward=VALUES(ward), admitted_at=VALUES(admitted_at),
               status=VALUES(status), discharged_at=NULL""",
            admissions,
        )

        demo_hash = generate_password_hash("Demo@123")
        cursor.execute("SELECT user_id FROM app_user WHERE username=%s", ("demo",))
        existing = cursor.fetchone()
        if existing:
            cursor.execute(
                "UPDATE app_user SET password_hash=%s, role='Receptionist' WHERE username='demo'",
                (demo_hash,),
            )
        else:
            cursor.execute(
                "INSERT INTO app_user (username, password_hash, role) VALUES ('demo', %s, 'Receptionist')",
                (demo_hash,),
            )

        connection.commit()
        cursor.execute("SELECT COUNT(*) FROM patient")
        patient_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM doctor")
        doctor_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM appointment")
        appointment_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM admission WHERE status='Admitted'")
        admission_count = cursor.fetchone()[0]
        print(f"Demo data ready - Patients: {patient_count}, Doctors: {doctor_count}, "
              f"Appointments: {appointment_count}, Admissions: {admission_count}")
        print("Demo login: username demo / password Demo@123")
    finally:
        cursor.close()
finally:
    connection.close()
