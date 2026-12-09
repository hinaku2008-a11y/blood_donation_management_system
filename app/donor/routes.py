from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.extensions import db
from app.models import User, BloodRequest, Donation, Notification

donor_bp = Blueprint("donor", __name__)

def donor_required(view):
    from functools import wraps
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role != "donor":
            flash("Donor access required.", "danger")
            return redirect(url_for("main.dashboard"))
        return view(*args, **kwargs)
    return wrapped

@donor_bp.route("/dashboard")
@donor_required
def dashboard():
    requests = BloodRequest.query.filter_by(status="Pending").order_by(BloodRequest.created_at.desc()).limit(8).all()
    donations = Donation.query.filter_by(donor_id=current_user.id).order_by(Donation.donation_date.desc()).all()
    return render_template("donor/dashboard.html", requests=requests, donations=donations)

@donor_bp.route("/profile", methods=["GET", "POST"])
@donor_required
def profile():
    if request.method == "POST":
        current_user.name = request.form.get("name", "").strip()[:100]
        current_user.phone = request.form.get("phone", "").strip()[:20]
        current_user.city = request.form.get("city", "").strip()[:80]
        current_user.is_available = request.form.get("is_available") == "on"
        db.session.commit()
        flash("Profile updated.", "success")
        return redirect(url_for("donor.profile"))
    return render_template("donor/profile.html")

@donor_bp.route("/search")
@donor_required
def search():
    blood_group = request.args.get("blood_group", "").upper()
    city = request.args.get("city", "").strip()
    query = User.query.filter_by(role="donor", is_available=True)
    if blood_group:
        query = query.filter_by(blood_group=blood_group)
    if city:
        query = query.filter(User.city.ilike(f"%{city}%"))
    donors = query.filter(User.id != current_user.id).order_by(User.name.asc()).all()
    return render_template("donor/search.html", donors=donors, blood_group=blood_group, city=city)
