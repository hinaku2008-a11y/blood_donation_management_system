from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user
from sqlalchemy.exc import IntegrityError
from email_validator import validate_email, EmailNotValidError
from app.extensions import db
from app.models import User

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "recipient")
        phone = request.form.get("phone", "").strip()
        city = request.form.get("city", "").strip()
        blood_group = request.form.get("blood_group", "").strip().upper()
        if not name or len(name) > 100 or not city:
            flash("Please enter your name and city.", "danger")
        elif role not in ("donor", "recipient"):
            flash("Choose a valid account type.", "danger")
        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
        elif blood_group not in ("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"):
            flash("Choose a valid blood group.", "danger")
        else:
            try:
                validate_email(email)
                user = User(name=name, email=email, role=role, phone=phone,
                            city=city, blood_group=blood_group)
                user.set_password(password)
                db.session.add(user)
                db.session.commit()
                flash("Account created. You can now log in.", "success")
                return redirect(url_for("auth.login"))
            except EmailNotValidError:
                flash("Enter a valid email address.", "danger")
            except IntegrityError:
                db.session.rollback()
                flash("An account with that email already exists.", "danger")
    return render_template("auth/register.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user, remember=True)
            return redirect(request.args.get("next") or url_for("main.dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("auth/login.html")

@auth_bp.route("/logout")
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.index"))
