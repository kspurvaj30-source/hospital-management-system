"""Privately configure and verify the local MySQL connection for this project."""

import getpass
import secrets
from pathlib import Path

import mysql.connector


# These are the local defaults used by this student project. Only the password
# needs to be entered interactively.
host = "localhost"
port = "3306"
user = "root"
password = getpass.getpass("MySQL password: ")
database = "hospital_management_system"

try:
    connection = mysql.connector.connect(
        host=host,
        port=int(port),
        user=user,
        password=password,
        database=database,
    )
    connection.close()
except mysql.connector.Error as error:
    raise SystemExit(f"Database connection failed: {error.msg}")

env_file = Path(__file__).with_name(".env")
env_file.write_text(
    "# Local settings - do not commit this file.\n"
    f"SECRET_KEY={secrets.token_urlsafe(32)}\n"
    f"DB_HOST={host}\n"
    f"DB_PORT={port}\n"
    f"DB_USER={user}\n"
    f"DB_PASSWORD={password}\n"
    f"DB_NAME={database}\n",
    encoding="utf-8",
)
print("Database connection verified and saved to .env.")
