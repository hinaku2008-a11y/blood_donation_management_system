from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from app.extensions import db
from app.models import User, BloodRequest, Notification, Donation

admin_bp = Blueprint("admin", __name__)

def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role != "admin":
            abort(403)
        return view(*args, **kwargs)
    return wrapped

@admin_bp.route("/")
@admin_required
def dashboard():
    stats = {
        "users": User.query.count(),
        "donors": User.query.filter_by(role="donor").count(),
        "recipients": User.query.filter_by(role="recipient").count(),
        "requests": BloodRequest.query.count(),
        "pending": BloodRequest.query.filter_by(status="Pending").count(),
    }
    recent = BloodRequest.query.order_by(BloodRequest.created_at.desc()).limit(10).all()
    groups = db.session.query(User.blood_group, db.func.count(User.id)).filter(User.role=="donor").group_by(User.blood_group).all()
    return render_template("admin/dashboard.html", stats=stats, recent=recent, groups=groups)

@admin_bp.route("/users")
@admin_required
def users():
    items = User.query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=items)

@admin_bp.route("/users/<int:user_id>/role", methods=["POST"])
@admin_required
def change_role(user_id):
    user = User.query.get_or_404(user_id)
    role = request.form.get("role")
    if role in ("donor", "recipient", "admin") and user.id != current_user.id:
        user.role = role
        db.session.commit()
        flash("User role updated.", "success")
    else:
        flash("That role change is not allowed.", "danger")
    return redirect(url_for("admin.users"))

@admin_bp.route("/requests")
@admin_required
def requests():
    items = BloodRequest.query.order_by(BloodRequest.created_at.desc()).all()
    return render_template("admin/requests.html", requests=items)

@admin_bp.route("/requests/<int:request_id>/status", methods=["POST"])
@admin_required
def update_status(request_id):
    item = BloodRequest.query.get_or_404(request_id)
    status = request.form.get("status")
    if status not in ("Pending", "In Progress", "Fulfilled", "Cancelled"):
        flash("Invalid request status.", "danger")
    else:
        item.status = status
        db.session.add(Notification(user_id=item.recipient_id, message=f"Your blood request #{item.id} status changed to {status}."))
        db.session.commit()
        flash("Request status updated.", "success")
    return redirect(url_for("admin.requests"))

@admin_bp.route("/donations", methods=["GET", "POST"])
@admin_required
def donations():
    if request.method == "POST":
        donor_id = request.form.get("donor_id", type=int)
        donor = User.query.filter_by(id=donor_id, role="donor").first()
        if donor:
            from datetime import date
            donation = Donation(donor_id=donor.id, donation_date=date.today(),
                                location=request.form.get("location", "").strip()[:150])
            db.session.add(donation)
            db.session.commit()
            flash("Donation history entry added.", "success")
        else:
            flash("Select a valid donor account.", "danger")
        return redirect(url_for("admin.donations"))
    donors = User.query.filter_by(role="donor").order_by(User.name.asc()).all()
    entries = Donation.query.order_by(Donation.donation_date.desc()).all()
    return render_template("admin/donations.html", donors=donors, entries=entries)
