import os
from datetime import datetime
from functools import wraps
from pathlib import Path
import mysql.connector
from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

LOCAL_ENV = {}


def load_local_env():
    """Load simple KEY=VALUE settings from the local, ignored .env file."""
    env_path = Path(__file__).with_name(".env")
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        LOCAL_ENV[key] = value.strip().strip('"').strip("'")
        # A blank inherited value should not override the local .env setting.
        if not os.getenv(key):
            os.environ[key] = LOCAL_ENV[key]


def setting(key, default=""):
    """Prefer a non-empty environment variable, otherwise use local .env."""
    return os.getenv(key) or LOCAL_ENV.get(key, default)


load_local_env()

app = Flask(__name__)
app.config["SECRET_KEY"] = setting("SECRET_KEY", "development-only-change-me")

def db():
    return mysql.connector.connect(
        host=setting("DB_HOST", "localhost"), port=int(setting("DB_PORT", "3306")),
        user=setting("DB_USER", "root"), password=setting("DB_PASSWORD"),
        database=setting("DB_NAME", "hospital_management_system"))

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
        except mysql.connector.Error as error:
            flash(f"Database connection failed: {error.msg}", "danger")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirmation = request.form.get("confirmation", "")

        if len(username) < 3:
            flash("Username must contain at least 3 characters.", "danger")
        elif len(password) < 6:
            flash("Password must contain at least 6 characters.", "danger")
        elif password != confirmation:
            flash("Passwords do not match.", "danger")
        else:
            try:
                if query("SELECT user_id FROM app_user WHERE username=%s", (username,), one=True):
                    flash("That username is already registered.", "danger")
                else:
                    query(
                        "INSERT INTO app_user (username, password_hash, role) VALUES (%s, %s, 'Receptionist')",
                        (username, generate_password_hash(password)),
                        commit=True,
                    )
                    flash("Account created. Please sign in.", "success")
                    return redirect(url_for("login"))
            except mysql.connector.Error as error:
                flash(f"Database connection failed: {error.msg}", "danger")
    return render_template("register.html")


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
    except mysql.connector.Error as error:
        counts, appointments = {}, []
        flash(f"Database connection failed: {error.msg}", "danger")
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
        status = request.form.get("status", "Scheduled")
        if status not in {"Pending", "Scheduled", "Completed"}:
            flash("Choose a valid appointment status.", "danger")
            return redirect(url_for("appointments"))
        query("INSERT INTO appointment(patient_id,doctor_id,appointment_at,status,notes) VALUES(%s,%s,%s,%s,%s)",
              (request.form["patient_id"], request.form["doctor_id"], datetime.fromisoformat(request.form["appointment_at"]), status, request.form.get("notes")), commit=True)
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
