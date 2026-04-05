"""Admin panel routes — global semester management, user management, holiday management."""

from datetime import date, datetime
from functools import wraps

from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import User, Semester, Leave, CustomHoliday
from app.attendance import (
    calculate_attendance,
    get_all_rainy_holiday_days,
    count_leave_working_days,
    count_weekdays,
)
from app.holidays import (
    ALL_HOLIDAYS,
    get_effective_holidays,
    is_national_holiday,
    is_tn_state_holiday,
)

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(f):
    """Decorator that ensures the current user is an admin."""

    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            flash("Admin access required.", "error")
            return redirect(url_for("main.dashboard"))
        return f(*args, **kwargs)

    return decorated


# ── Dashboard ────────────────────────────────────────────────────────────────


@admin_bp.route("/")
@admin_required
def panel():
    """Admin dashboard — global semester overview + all users."""
    semester = Semester.query.order_by(Semester.id.desc()).first()
    users = User.query.order_by(User.created_at).all()
    user_data = []

    for user in users:
        stats = None
        total_leaves = 0
        if semester:
            leaves = Leave.query.filter_by(
                semester_id=semester.id, user_id=user.id
            ).all()
            stats = calculate_attendance(semester, leaves)
            total_leaves = stats["personal_leaves_taken"]

        user_data.append(
            {
                "user": user,
                "stats": stats,
                "total_leaves": total_leaves,
            }
        )

    return render_template("admin/panel.html", semester=semester, user_data=user_data)


# ── Global Semester Management ───────────────────────────────────────────────


@admin_bp.route("/semester/create", methods=["POST"])
@admin_required
def create_semester():
    """Create the global semester (only one allowed at a time)."""
    existing = Semester.query.first()
    if existing:
        flash(
            "A semester already exists. Delete it first to create a new one.", "error"
        )
        return redirect(url_for("admin.panel"))

    name = request.form.get("name", "").strip()
    start_str = request.form.get("start_date")
    end_str = request.form.get("end_date")

    if not name or not start_str or not end_str:
        flash("All fields are required.", "error")
        return redirect(url_for("admin.panel"))

    start_date = date.fromisoformat(start_str)
    end_date = date.fromisoformat(end_str)

    if end_date <= start_date:
        flash("End date must be after start date.", "error")
        return redirect(url_for("admin.panel"))

    eff_holidays = get_effective_holidays()
    holidays_in_range = sum(
        1 for d in eff_holidays if start_date <= d <= end_date and d.weekday() < 5
    )
    working = count_weekdays(start_date, end_date) - holidays_in_range
    if working != 60:
        flash(
            f"Semester must have exactly 60 working days. Currently {working} in the selected range.",
            "error",
        )
        return redirect(url_for("admin.panel"))

    semester = Semester(
        name=name,
        start_date=start_date,
        end_date=end_date,
        created_by=current_user.id,
    )
    db.session.add(semester)
    db.session.commit()
    flash("Semester created successfully!", "success")
    return redirect(url_for("admin.panel"))


@admin_bp.route("/semester/update", methods=["POST"])
@admin_required
def update_semester():
    """Update the global semester dates."""
    semester = Semester.query.order_by(Semester.id.desc()).first()
    if not semester:
        flash("No semester found.", "error")
        return redirect(url_for("admin.panel"))

    start_str = request.form.get("start_date")
    end_str = request.form.get("end_date")

    if start_str:
        semester.start_date = date.fromisoformat(start_str)
    if end_str:
        semester.end_date = date.fromisoformat(end_str)

    if semester.end_date <= semester.start_date:
        flash("End date must be after start date.", "error")
        return redirect(url_for("admin.panel"))

    db.session.commit()
    flash("Semester updated.", "success")
    return redirect(url_for("admin.panel"))


@admin_bp.route("/semester/delete", methods=["POST"])
@admin_required
def delete_semester():
    """Delete the global semester and ALL user leaves."""
    semester = Semester.query.order_by(Semester.id.desc()).first()
    if semester:
        Leave.query.filter_by(semester_id=semester.id).delete()
        db.session.delete(semester)
        db.session.commit()
        flash("Semester and all leaves deleted.", "success")
    return redirect(url_for("admin.panel"))


# ── User Management ─────────────────────────────────────────────────────────


@admin_bp.route("/user/<int:user_id>")
@admin_required
def user_detail(user_id):
    """View and manage a specific user's leaves."""
    user = db.session.get(User, user_id)
    if not user:
        flash("User not found.", "error")
        return redirect(url_for("admin.panel"))

    semester = Semester.query.order_by(Semester.id.desc()).first()
    stats = None
    leaves = []
    excluded_dates = set()
    effective_holidays = get_effective_holidays()

    if semester:
        leaves = (
            Leave.query.filter_by(semester_id=semester.id, user_id=user.id)
            .order_by(Leave.start_date)
            .all()
        )
        stats = calculate_attendance(semester, leaves)
        rainy = get_all_rainy_holiday_days(leaves)
        for d in effective_holidays:
            if semester.start_date <= d <= semester.end_date and d.weekday() < 5:
                excluded_dates.add(d)
        excluded_dates |= rainy

    def leave_day_count(leave):
        if leave.leave_type == "rainy":
            holiday_only = set()
            for d in effective_holidays:
                if semester.start_date <= d <= semester.end_date and d.weekday() < 5:
                    holiday_only.add(d)
            return count_leave_working_days(
                leave.start_date, leave.end_date, holiday_only
            )
        return count_leave_working_days(
            leave.start_date, leave.end_date, excluded_dates
        )

    return render_template(
        "admin/user_detail.html",
        target_user=user,
        semester=semester,
        stats=stats,
        leaves=leaves,
        leave_day_count=leave_day_count,
    )


@admin_bp.route("/user/<int:user_id>/toggle-admin", methods=["POST"])
@admin_required
def toggle_admin(user_id):
    """Promote or demote a user's admin status."""
    user = db.session.get(User, user_id)
    if not user:
        flash("User not found.", "error")
        return redirect(url_for("admin.panel"))

    if user.id == current_user.id:
        flash("You can't change your own admin status.", "error")
        return redirect(url_for("admin.user_detail", user_id=user_id))

    user.is_admin = not user.is_admin
    db.session.commit()
    status = "promoted to admin" if user.is_admin else "removed from admin"
    flash(f"{user.username} has been {status}.", "success")
    return redirect(url_for("admin.user_detail", user_id=user_id))


@admin_bp.route("/user/<int:user_id>/delete", methods=["POST"])
@admin_required
def delete_user(user_id):
    """Delete a user and all their leaves."""
    user = db.session.get(User, user_id)
    if not user:
        flash("User not found.", "error")
        return redirect(url_for("admin.panel"))

    if user.id == current_user.id:
        flash("You can't delete yourself.", "error")
        return redirect(url_for("admin.user_detail", user_id=user_id))

    # Delete user's leaves only (semester is global)
    Leave.query.filter_by(user_id=user.id).delete()
    db.session.delete(user)
    db.session.commit()
    flash(f"User {user.username} has been deleted.", "success")
    return redirect(url_for("admin.panel"))


# ── Leave Management (Admin overrides) ───────────────────────────────────────


@admin_bp.route("/user/<int:user_id>/leave/add", methods=["POST"])
@admin_required
def add_user_leave(user_id):
    """Admin can add a leave for any user."""
    user = db.session.get(User, user_id)
    if not user:
        flash("User not found.", "error")
        return redirect(url_for("admin.panel"))

    semester = Semester.query.order_by(Semester.id.desc()).first()
    if not semester:
        flash("No active semester.", "error")
        return redirect(url_for("admin.user_detail", user_id=user_id))

    start_str = request.form.get("start_date")
    end_str = request.form.get("end_date")
    leave_type = request.form.get("leave_type", "personal")

    if not start_str or not end_str:
        flash("Start and end dates are required.", "error")
        return redirect(url_for("admin.user_detail", user_id=user_id))

    start_date = date.fromisoformat(start_str)
    end_date = date.fromisoformat(end_str)

    if start_date > end_date:
        flash("Start date must be on or before end date.", "error")
        return redirect(url_for("admin.user_detail", user_id=user_id))

    leave = Leave(
        semester_id=semester.id,
        user_id=user.id,
        start_date=start_date,
        end_date=end_date,
        leave_type=leave_type,
    )
    db.session.add(leave)
    db.session.commit()
    flash(f"Leave added for {user.username}.", "success")
    return redirect(url_for("admin.user_detail", user_id=user_id))


@admin_bp.route("/user/<int:user_id>/leave/<int:leave_id>/delete", methods=["POST"])
@admin_required
def delete_user_leave(user_id, leave_id):
    """Admin can delete any user's leave."""
    leave = db.session.get(Leave, leave_id)
    if not leave:
        flash("Leave not found.", "error")
        return redirect(url_for("admin.user_detail", user_id=user_id))

    db.session.delete(leave)
    db.session.commit()
    flash("Leave removed.", "success")
    return redirect(url_for("admin.user_detail", user_id=user_id))


# ── Holiday Management ───────────────────────────────────────────────────────


@admin_bp.route("/holidays")
@admin_required
def holidays():
    """Manage public holidays — view, add, remove."""
    effective = get_effective_holidays()
    custom = CustomHoliday.query.order_by(CustomHoliday.date).all()

    # Determine available years and selected filter
    all_years = sorted({d.year for d in effective})
    current_year = date.today().year
    selected_year = request.args.get("year", str(current_year), type=str)
    try:
        selected_year = int(selected_year)
    except ValueError:
        selected_year = current_year

    # Build lookup of custom holiday categories
    custom_categories = {
        ch.date: ch.holiday_type for ch in custom if ch.holiday_type != "removed"
    }

    # Build a unified list of all holidays with their source, filtered by year
    holiday_list = []
    for d in sorted(effective.keys()):
        if d.year != selected_year:
            continue
        if d in custom_categories:
            source = custom_categories[d]
        elif is_national_holiday(d):
            source = "national"
        elif is_tn_state_holiday(d):
            source = "tn_state"
        else:
            source = "official"
        holiday_list.append(
            {
                "date": d,
                "name": effective[d],
                "source": source,
                "removable": True,
            }
        )

    # Also show removed holidays so admin can re-add them
    removed = [ch for ch in custom if ch.holiday_type == "removed"]

    return render_template(
        "admin/holidays.html",
        holidays=holiday_list,
        removed=removed,
        years=all_years,
        selected_year=selected_year,
    )


@admin_bp.route("/holidays/add", methods=["POST"])
@admin_required
def add_holiday():
    """Add a new official holiday."""
    date_str = request.form.get("date")
    name = request.form.get("name", "").strip()
    holiday_type = request.form.get("holiday_type", "official")

    if holiday_type not in ("national", "tn_state", "official"):
        holiday_type = "official"

    if not date_str or not name:
        flash("Date and name are required.", "error")
        return redirect(url_for("admin.holidays"))

    holiday_date = date.fromisoformat(date_str)

    # Check if it already exists as a removed override — if so, delete that override
    existing = CustomHoliday.query.filter_by(date=holiday_date).first()
    if existing:
        if existing.holiday_type == "removed":
            db.session.delete(existing)
            db.session.commit()
            flash(
                f'Holiday "{name}" on {holiday_date.strftime("%d/%m/%Y")} restored.',
                "success",
            )
        else:
            flash("A custom holiday already exists on that date.", "error")
        return redirect(url_for("admin.holidays"))

    # Check if it's already a hardcoded holiday
    if holiday_date in ALL_HOLIDAYS:
        flash("That date is already a public holiday.", "error")
        return redirect(url_for("admin.holidays"))

    ch = CustomHoliday(
        date=holiday_date,
        name=name,
        holiday_type=holiday_type,
        added_by=current_user.id,
    )
    db.session.add(ch)
    db.session.commit()
    flash(f'Holiday "{name}" added for {holiday_date.strftime("%d/%m/%Y")}.', "success")
    return redirect(url_for("admin.holidays"))


@admin_bp.route("/holidays/remove", methods=["POST"])
@admin_required
def remove_holiday():
    """Remove a holiday (hardcoded ones get an override entry, custom ones get deleted)."""
    date_str = request.form.get("date")
    if not date_str:
        flash("Date is required.", "error")
        return redirect(url_for("admin.holidays"))

    holiday_date = date.fromisoformat(date_str)

    # If it's a custom holiday (any non-removed type), just delete it
    custom = (
        CustomHoliday.query.filter_by(date=holiday_date)
        .filter(CustomHoliday.holiday_type != "removed")
        .first()
    )
    if custom:
        db.session.delete(custom)
        db.session.commit()
        flash("Custom holiday removed.", "success")
        return redirect(url_for("admin.holidays"))

    # If it's a hardcoded holiday, mark it as removed
    if holiday_date in ALL_HOLIDAYS:
        existing = CustomHoliday.query.filter_by(date=holiday_date).first()
        if existing:
            flash("Already removed.", "error")
            return redirect(url_for("admin.holidays"))
        name = ALL_HOLIDAYS[holiday_date]
        ch = CustomHoliday(
            date=holiday_date,
            name=name,
            holiday_type="removed",
            added_by=current_user.id,
        )
        db.session.add(ch)
        db.session.commit()
        flash(f'Holiday "{name}" removed.', "success")
        return redirect(url_for("admin.holidays"))

    flash("Holiday not found.", "error")
    return redirect(url_for("admin.holidays"))


@admin_bp.route("/holidays/restore", methods=["POST"])
@admin_required
def restore_holiday():
    """Restore a previously removed hardcoded holiday."""
    date_str = request.form.get("date")
    if not date_str:
        flash("Date is required.", "error")
        return redirect(url_for("admin.holidays"))

    holiday_date = date.fromisoformat(date_str)
    override = CustomHoliday.query.filter_by(
        date=holiday_date, holiday_type="removed"
    ).first()
    if override:
        db.session.delete(override)
        db.session.commit()
        flash(f'Holiday "{override.name}" restored.', "success")
    else:
        flash("No removed holiday found for that date.", "error")

    return redirect(url_for("admin.holidays"))
