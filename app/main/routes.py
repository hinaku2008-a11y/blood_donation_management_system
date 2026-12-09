from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from app.models import User, BloodRequest, Notification, Donation

main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return render_template("index.html")

@main_bp.route("/dashboard")
@login_required
def dashboard():
    if current_user.role == "admin":
        return redirect(url_for("admin.dashboard"))
    if current_user.role == "donor":
        return redirect(url_for("donor.dashboard"))
    return redirect(url_for("recipient.dashboard"))

@main_bp.app_context_processor
def inject_notifications():
    if current_user.is_authenticated:
        return {"unread_notifications": Notification.query.filter_by(user_id=current_user.id, is_read=False).count()}
    return {"unread_notifications": 0}

@main_bp.route("/notifications")
@login_required
def notifications():
    items = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).all()
    for item in items:
        item.is_read = True
    from app.extensions import db
    db.session.commit()
    return render_template("notifications.html", notifications=items)
