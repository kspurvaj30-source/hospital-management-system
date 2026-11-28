import os
from datetime import datetime
from functools import wraps
import mysql.connector
from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "development-only-change-me")

def db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"), port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"), password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "hospital_management_system"))

def query(sql, values=(), one=False, commit=False):
    connection = db()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(sql, values)
        if commit:
            connection.commit()
            return cursor.lastrowid
        rows = cursor.fetchall()
        return rows[0] if one and rows else (None if one else rows)
    finally:
        cursor.close()
        connection.close()

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        try:
            user = query("SELECT * FROM app_user WHERE username=%s", (request.form.get("username", "").strip(),), one=True)
            if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
                session.clear()
                session.update(user_id=user["user_id"], username=user["username"], role=user["role"])
                return redirect(url_for("dashboard"))
            flash("Invalid username or password.", "danger")
        except mysql.connector.Error:
            flash("Database connection failed. Check .env and import schema.sql.", "danger")
    return render_template("login.html")

@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.get("/dashboard")
@login_required
def dashboard():
    try:
        counts = {
            "Patients": query("SELECT COUNT(*) total FROM patient", one=True)["total"],
            "Doctors": query("SELECT COUNT(*) total FROM doctor", one=True)["total"],
            "Today's visits": query("SELECT COUNT(*) total FROM appointment WHERE DATE(appointment_at)=CURDATE()", one=True)["total"],
            "Admissions": query("SELECT COUNT(*) total FROM admission WHERE status='Admitted'", one=True)["total"]}
        appointments = query("""SELECT p.name patient_name,d.name doctor_name,a.appointment_at,a.status
            FROM appointment a JOIN patient p ON p.patient_id=a.patient_id
            JOIN doctor d ON d.doctor_id=a.doctor_id ORDER BY a.appointment_at DESC LIMIT 8""")
    except mysql.connector.Error:
        counts, appointments = {}, []
        flash("Database connection failed. Check your configuration.", "danger")
    return render_template("dashboard.html", counts=counts, appointments=appointments)

@app.route("/patients", methods=["GET", "POST"])
@login_required
def patients():
    if request.method == "POST":
        try:
            fields = ("name", "date_of_birth", "gender", "phone", "email", "address")
            query("INSERT INTO patient(name,date_of_birth,gender,phone,email,address) VALUES(%s,%s,%s,%s,%s,%s)",
                  tuple(request.form.get(key) or None for key in fields), commit=True)
            flash("Patient registered.", "success")
            return redirect(url_for("patients"))
        except mysql.connector.Error as error:
            flash(error.msg, "danger")
    return render_template("patients.html", patients=query("SELECT * FROM patient ORDER BY patient_id DESC"))

@app.route("/appointments", methods=["GET", "POST"])
@login_required
def appointments():
    patient_list = query("SELECT patient_id,name FROM patient ORDER BY name")
    doctor_list = query("SELECT doctor_id,name,specialization FROM doctor ORDER BY name")
    if request.method == "POST":
        query("INSERT INTO appointment(patient_id,doctor_id,appointment_at,notes) VALUES(%s,%s,%s,%s)",
              (request.form["patient_id"], request.form["doctor_id"], datetime.fromisoformat(request.form["appointment_at"]), request.form.get("notes")), commit=True)
        flash("Appointment booked.", "success")
        return redirect(url_for("appointments"))
    records = query("""SELECT p.name patient_name,d.name doctor_name,a.appointment_at,a.status
        FROM appointment a JOIN patient p ON p.patient_id=a.patient_id JOIN doctor d ON d.doctor_id=a.doctor_id
        ORDER BY a.appointment_at DESC""")
    return render_template("appointments.html", appointments=records, patients=patient_list, doctors=doctor_list)

@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    app.run(debug=True)
