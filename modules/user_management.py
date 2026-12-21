import re
from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.security import generate_password_hash
from db import query_all, query_one, execute
from modules.authentication import role_required

users_bp = Blueprint("users", __name__, url_prefix="/admin/users")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@users_bp.route("/")
@role_required("admin")
def list_users():
    users = query_all(
        "SELECT user_id, full_name, username, email, role, is_active, last_login "
        "FROM users ORDER BY role, full_name"
    )
    return render_template("users.html", users=users)


@users_bp.route("/create", methods=["POST"])
@role_required("admin")
def create_user():
    full_name = request.form.get("full_name", "").strip()
    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")

    errors = []
    if not full_name: errors.append("Full name is required.")
    if not re.fullmatch(r"[A-Za-z0-9_.]{4,30}", username):
        errors.append("Username must be 4-30 characters: letters, numbers, _ or .")
    if not EMAIL_RE.match(email): errors.append("Enter a valid email.")
    if len(password) < 8: errors.append("Password must be at least 8 characters.")
    if not errors and query_one(
            "SELECT user_id FROM users WHERE username = %s OR email = %s",
            (username, email)):
        errors.append("Username or email already exists.")

    if errors:
        for e in errors:
            flash(e, "danger")
    else:
        execute(
            "INSERT INTO users (full_name, username, email, password_hash, role) "
            "VALUES (%s, %s, %s, %s, 'municipality')",
            (full_name, username, email, generate_password_hash(password)),
        )
        flash(f"Municipality account '{username}' created.", "success")
    return redirect(url_for("users.list_users"))


@users_bp.route("/<int:user_id>/toggle", methods=["POST"])
@role_required("admin")
def toggle_user(user_id):
    user = query_one("SELECT role, is_active FROM users WHERE user_id = %s", (user_id,))
    if not user or user["role"] != "municipality":
        flash("Only municipality accounts can be changed here.", "danger")
    else:
        execute("UPDATE users SET is_active = %s WHERE user_id = %s",
                (0 if user["is_active"] else 1, user_id))
        flash("Account status updated.", "success")
    return redirect(url_for("users.list_users"))


@users_bp.route("/<int:user_id>/reset-password", methods=["POST"])
@role_required("admin")
def reset_password(user_id):
    password = request.form.get("password", "")
    user = query_one("SELECT role FROM users WHERE user_id = %s", (user_id,))
    if not user or user["role"] != "municipality":
        flash("Only municipality accounts can be changed here.", "danger")
    elif len(password) < 8:
        flash("Password must be at least 8 characters.", "danger")
    else:
        execute("UPDATE users SET password_hash = %s WHERE user_id = %s",
                (generate_password_hash(password), user_id))
        flash("Password reset.", "success")
    return redirect(url_for("users.list_users"))