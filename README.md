# Hospital Management System

A Flask and MySQL web application for managing patients, doctors, appointments, admissions, prescriptions, bills and payments.

## Included

- Role-aware sign-in and dashboard
- Patient registration
- Appointment scheduling
- MySQL schema with primary and foreign keys

## Run locally

1. Import schema.sql into MySQL.
2. Copy .env.example to .env and enter database credentials.
3. Run pip install -r requirements.txt.
4. Create an app_user account with a Werkzeug password hash.
5. Run python app.py and open http://127.0.0.1:5000.

Do not commit .env, real patient data or passwords.
