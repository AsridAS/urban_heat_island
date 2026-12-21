import re
from functools import wraps
from flask import (Blueprint, render_template, request, redirect,
                   url_for, session, flash, abort)
from werkzeug.security import check_password_hash, generate_password_hash
from db import query_one, execute

auth_bp = Blueprint("auth", __name__)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped


def role_required(*roles):
    """Usage: @role_required('admin')  or  @role_required('admin','municipality')"""
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if session.get("role") not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Enter both username and password.", "danger")
            return render_template("login.html")

        user = query_one("SELECT * FROM users WHERE username = %s", (username,))
        if user and user["is_active"] and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["user_id"]
            session["username"] = user["username"]
            session["full_name"] = user["full_name"]
            session["role"] = user["role"]
            execute("UPDATE users SET last_login = NOW() WHERE user_id = %s",
                    (user["user_id"],))
            if user["role"] == "admin":
                return redirect(url_for("admin_dashboard"))
            return redirect(url_for("municipality_dashboard"))

        flash("Invalid username or password.", "danger")
    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@auth_bp.route("/profile", methods=["GET", "POST"])
@role_required("admin")
def profile():
    uid = session["user_id"]
    if request.method == "POST":
        action = request.form.get("action")
        if action == "details":
            full_name = request.form.get("full_name", "").strip()
            email = request.form.get("email", "").strip()
            if not full_name:
                flash("Full name is required.", "danger")
            elif not EMAIL_RE.match(email):
                flash("Enter a valid email.", "danger")
            elif query_one("SELECT user_id FROM users WHERE email = %s AND user_id <> %s",
                           (email, uid)):
                flash("That email is already used by another account.", "danger")
            else:
                execute("UPDATE users SET full_name = %s, email = %s WHERE user_id = %s",
                        (full_name, email, uid))
                session["full_name"] = full_name
                flash("Profile updated.", "success")
        elif action == "password":
            current = request.form.get("current_password", "")
            new = request.form.get("new_password", "")
            confirm = request.form.get("confirm_password", "")
            row = query_one("SELECT password_hash FROM users WHERE user_id = %s", (uid,))
            if not check_password_hash(row["password_hash"], current):
                flash("Current password is incorrect.", "danger")
            elif len(new) < 8:
                flash("New password must be at least 8 characters.", "danger")
            elif new != confirm:
                flash("New passwords do not match.", "danger")
            else:
                execute("UPDATE users SET password_hash = %s WHERE user_id = %s",
                        (generate_password_hash(new), uid))
                flash("Password changed.", "success")
        return redirect(url_for("auth.profile"))

    user = query_one(
        "SELECT full_name, username, email, role, last_login FROM users WHERE user_id = %s",
        (uid,))
    return render_template("profile.html", user=user)