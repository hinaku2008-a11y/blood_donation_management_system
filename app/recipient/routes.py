from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.extensions import db
from app.models import BloodRequest, User, Notification

recipient_bp = Blueprint("recipient", __name__)

def recipient_required(view):
    from functools import wraps
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role != "recipient":
            flash("Recipient access required.", "danger")
            return redirect(url_for("main.dashboard"))
        return view(*args, **kwargs)
    return wrapped

@recipient_bp.route("/dashboard")
@recipient_required
def dashboard():
    requests = BloodRequest.query.filter_by(recipient_id=current_user.id).order_by(BloodRequest.created_at.desc()).all()
    return render_template("recipient/dashboard.html", requests=requests)

@recipient_bp.route("/profile", methods=["GET", "POST"])
@recipient_required
def profile():
    if request.method == "POST":
        current_user.name = request.form.get("name", "").strip()[:100]
        current_user.phone = request.form.get("phone", "").strip()[:20]
        current_user.city = request.form.get("city", "").strip()[:80]
        if not current_user.name or not current_user.city:
            flash("Name and city are required.", "danger")
        else:
            db.session.commit()
            flash("Profile updated.", "success")
            return redirect(url_for("recipient.profile"))
    return render_template("recipient/profile.html")

@recipient_bp.route("/search")
@recipient_required
def search_donors():
    blood_group = request.args.get("blood_group", "").upper()
    city = request.args.get("city", "").strip()
    query = User.query.filter_by(role="donor", is_available=True)
    if blood_group:
        query = query.filter_by(blood_group=blood_group)
    if city:
        query = query.filter(User.city.ilike(f"%{city}%"))
    donors = query.order_by(User.name.asc()).all()
    return render_template("donor/search.html", donors=donors, blood_group=blood_group, city=city)

@recipient_bp.route("/request/new", methods=["GET", "POST"])
@recipient_required
def new_request():
    if request.method == "POST":
        group = request.form.get("blood_group", "").upper()
        city = request.form.get("city", "").strip()
        hospital = request.form.get("hospital", "").strip()
        try:
            units = int(request.form.get("units", "1"))
            needed_by = date.fromisoformat(request.form.get("needed_by")) if request.form.get("needed_by") else None
        except (ValueError, TypeError):
            units, needed_by = 0, None
        if group not in ("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-") or not city or not hospital or not 1 <= units <= 10:
            flash("Please provide valid request details (1–10 units).", "danger")
        else:
            item = BloodRequest(recipient_id=current_user.id, blood_group=group, units=units,
                city=city, hospital=hospital, needed_by=needed_by,
                urgency=request.form.get("urgency", "Normal"),
                details=request.form.get("details", "").strip()[:500])
            if item.urgency not in ("Normal", "Urgent", "Critical"):
                item.urgency = "Normal"
            db.session.add(item)
            db.session.flush()
            donors = User.query.filter_by(role="donor", blood_group=group, is_available=True).filter(User.city.ilike(f"%{city}%")).all()
            for donor in donors:
                db.session.add(Notification(user_id=donor.id, message=f"A {group} blood request was posted in {city}. Please contact the recipient through the listed hospital or appropriate authorized channel."))
            db.session.commit()
            flash("Blood request submitted.", "success")
            return redirect(url_for("recipient.dashboard"))
    return render_template("recipient/new_request.html")

@recipient_bp.route("/requests/<int:request_id>")
@recipient_required
def request_detail(request_id):
    item = BloodRequest.query.filter_by(id=request_id, recipient_id=current_user.id).first_or_404()
    return render_template("recipient/request_detail.html", item=item)
