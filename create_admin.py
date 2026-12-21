import getpass
from werkzeug.security import generate_password_hash
from db import query_one, execute

print("Create the administrator account")
full_name = input("Full name: ").strip()
username = input("Username: ").strip()
email = input("Email: ").strip()
password = getpass.getpass("Password (min 8 characters): ")

if len(password) < 8:
    raise SystemExit("Password too short.")

if query_one("SELECT user_id FROM users WHERE username = %s OR email = %s",
             (username, email)):
    raise SystemExit("That username or email already exists.")

execute(
    "INSERT INTO users (full_name, username, email, password_hash, role) "
    "VALUES (%s, %s, %s, %s, 'admin')",
    (full_name, username, email, generate_password_hash(password)),
)
print("Admin created. You can now log in.")