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
4. Set `DB_PASSWORD` to your local MySQL password.
5. Create an `app_user` account with a Werkzeug password hash:

   ```powershell
   .\.venv\Scripts\python.exe setup_admin.py
   ```

6. Start the local site:

   ```powershell
   .\.venv\Scripts\flask.exe --app app run --host 127.0.0.1 --port 8000 --no-reload
   ```

7. Open `http://127.0.0.1:8000` in the browser address bar.

If MySQL reports `Access denied for user 'root'@'localhost'`, verify that
`DB_PASSWORD` matches the configured local MySQL account before running the app.

Do not commit .env, real patient data or passwords.
