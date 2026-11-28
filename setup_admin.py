"""Create or replace a local Hospital Management System administrator account."""

import getpass

from werkzeug.security import generate_password_hash

from app import query


username = input("Admin username [admin]: ").strip() or "admin"
password = getpass.getpass("Application password: ")
confirmation = getpass.getpass("Confirm application password: ")

if not password:
    raise SystemExit("Password cannot be empty.")
if password != confirmation:
    raise SystemExit("Passwords do not match.")

existing = query("SELECT user_id FROM app_user WHERE username = %s", (username,), one=True)
if existing:
    query(
        "UPDATE app_user SET password_hash = %s, role = 'Administrator' WHERE user_id = %s",
        (generate_password_hash(password), existing["user_id"]),
        commit=True,
    )
    print(f"Administrator '{username}' updated.")
else:
    query(
        "INSERT INTO app_user (username, password_hash, role) VALUES (%s, %s, 'Administrator')",
        (username, generate_password_hash(password)),
        commit=True,
    )
    print(f"Administrator '{username}' created.")
