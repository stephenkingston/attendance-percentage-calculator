from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Semester, Leave
from app.attendance import (
    calculate_attendance,
    count_weekdays,
    count_leave_working_days,
    check_leave_overlap,
    get_all_rainy_holiday_days,
    get_today_ist,
)
from app.holidays import (
    ALL_HOLIDAYS,
    get_effective_holidays,
    is_national_holiday,
    is_tn_state_holiday,
)
import pytz

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    return redirect(url_for("auth.login"))


@main_bp.route("/dashboard")
@login_required
def dashboard():
    semester = (
        Semester.query.filter_by(user_id=current_user.id)
        .order_by(Semester.id.desc())
        .first()
    )
    stats = None
    leaves = []
    excluded_dates = set()

    effective_holidays = get_effective_holidays()

    if semester:
        leaves = Leave.query.filter_by(semester_id=semester.id).all()
        stats = calculate_attendance(semester, leaves)
        rainy = get_all_rainy_holiday_days(leaves)
        for d in effective_holidays:
            if semester.start_date <= d <= semester.end_date and d.weekday() < 5:
                excluded_dates.add(d)
        excluded_dates |= rainy

    today = datetime.now(pytz.timezone("Asia/Kolkata")).strftime("%d/%m/%Y (%A)")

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
        "dashboard.html",
        semester=semester,
        stats=stats,
        leaves=leaves,
        today=today,
        leave_day_count=leave_day_count,
    )


@main_bp.route("/semester/create", methods=["POST"])
@login_required
def create_semester():
    name = request.form.get("name", "").strip()
    start_date_str = request.form.get("start_date")
    end_date_str = request.form.get("end_date")

    if not name or not start_date_str or not end_date_str:
        flash("All fields are required.", "error")
        return redirect(url_for("main.dashboard"))

    from datetime import date

    start_date = date.fromisoformat(start_date_str)
    end_date = date.fromisoformat(end_date_str)

    if end_date <= start_date:
        flash("End date must be after start date.", "error")
        return redirect(url_for("main.dashboard"))

    eff_holidays = get_effective_holidays()
    holidays_in_range = sum(
        1 for d in eff_holidays if start_date <= d <= end_date and d.weekday() < 5
    )
    working = count_weekdays(start_date, end_date) - holidays_in_range
    if working != 60:
        flash(
            f"Semester must have exactly 60 working days (weekdays minus public holidays). Currently {working} working days in the selected range.",
            "error",
        )
        return redirect(url_for("main.dashboard"))

    existing = Semester.query.filter_by(user_id=current_user.id).first()
    if existing:
        flash(
            "You already have a semester. Delete it first to create a new one.", "error"
        )
        return redirect(url_for("main.dashboard"))

    semester = Semester(
        user_id=current_user.id, name=name, start_date=start_date, end_date=end_date
    )
    db.session.add(semester)
    db.session.commit()

    flash("Semester created successfully!", "success")
    return redirect(url_for("main.dashboard"))


@main_bp.route("/semester/delete", methods=["POST"])
@login_required
def delete_semester():
    semester = Semester.query.filter_by(user_id=current_user.id).first()
    if semester:
        Leave.query.filter_by(semester_id=semester.id).delete()
        db.session.delete(semester)
        db.session.commit()
        flash("Semester deleted.", "success")
    return redirect(url_for("main.dashboard"))


@main_bp.route("/semester/update", methods=["POST"])
@login_required
def update_semester():
    semester = Semester.query.filter_by(user_id=current_user.id).first()
    if not semester:
        flash("No semester found.", "error")
        return redirect(url_for("main.dashboard"))

    end_date_str = request.form.get("end_date")
    if not end_date_str:
        flash("End date is required.", "error")
        return redirect(url_for("main.dashboard"))

    from datetime import date

    end_date = date.fromisoformat(end_date_str)

    if end_date <= semester.start_date:
        flash("End date must be after start date.", "error")
        return redirect(url_for("main.dashboard"))

    semester.end_date = end_date
    db.session.commit()

    flash("Semester end date updated.", "success")
    return redirect(url_for("main.dashboard"))


@main_bp.route("/leave/add", methods=["POST"])
@login_required
def add_leave():
    start_date_str = request.form.get("start_date")
    end_date_str = request.form.get("end_date")
    leave_type = request.form.get("leave_type", "personal")

    if not start_date_str or not end_date_str:
        flash("Start and end dates are required.", "error")
        return redirect(url_for("main.dashboard"))

    if leave_type not in ("personal", "rainy"):
        flash("Invalid leave type.", "error")
        return redirect(url_for("main.dashboard"))

    semester = Semester.query.filter_by(user_id=current_user.id).first()
    if not semester:
        flash("Create a semester first.", "error")
        return redirect(url_for("main.dashboard"))

    from datetime import date

    start_date = date.fromisoformat(start_date_str)
    end_date = date.fromisoformat(end_date_str)

    if start_date > end_date:
        flash("Start date must be on or before end date.", "error")
        return redirect(url_for("main.dashboard"))

    if start_date < semester.start_date or end_date > semester.end_date:
        flash("Leave dates must be within the semester range.", "error")
        return redirect(url_for("main.dashboard"))

    existing_leaves = Leave.query.filter_by(semester_id=semester.id).all()
    if check_leave_overlap(start_date, end_date, existing_leaves):
        flash("Leave dates overlap with an existing leave.", "error")
        return redirect(url_for("main.dashboard"))

    # Check if all weekdays in range are already public holidays
    eff_holidays = get_effective_holidays()
    actual_days = count_leave_working_days(start_date, end_date)
    holiday_names = []
    current = start_date
    from datetime import timedelta

    while current <= end_date:
        if current.weekday() < 5 and current in eff_holidays:
            holiday_names.append(
                f'{current.strftime("%d/%m/%Y")} is {eff_holidays[current]}'
            )
        current += timedelta(days=1)

    if actual_days == 0:
        flash("All days in this range are weekends.", "error")
        return redirect(url_for("main.dashboard"))

    if actual_days == len(holiday_names):
        flash(
            f'All weekdays in this range are already public holidays: {", ".join(holiday_names)}. No need to mark a leave.',
            "error",
        )
        return redirect(url_for("main.dashboard"))

    leave = Leave(
        semester_id=semester.id,
        start_date=start_date,
        end_date=end_date,
        leave_type=leave_type,
    )
    db.session.add(leave)
    db.session.commit()

    flash("Leave added.", "success")
    return redirect(url_for("main.dashboard"))


@main_bp.route("/leave/delete/<int:leave_id>", methods=["POST"])
@login_required
def delete_leave(leave_id):
    semester = Semester.query.filter_by(user_id=current_user.id).first()
    if not semester:
        flash("No semester found.", "error")
        return redirect(url_for("main.dashboard"))

    leave = Leave.query.filter_by(id=leave_id, semester_id=semester.id).first()
    if not leave:
        flash("Leave not found.", "error")
        return redirect(url_for("main.dashboard"))

    db.session.delete(leave)
    db.session.commit()
    flash("Leave removed.", "success")
    return redirect(url_for("main.dashboard"))


@main_bp.route("/api/all-holidays")
@login_required
def api_all_holidays():
    eff = get_effective_holidays()
    return jsonify([{"date": d.isoformat()} for d in eff])


@main_bp.route("/api/holidays")
@login_required
def api_holidays():
    semester = Semester.query.filter_by(user_id=current_user.id).first()
    if not semester:
        return jsonify([])

    from app.models import CustomHoliday

    custom_categories = {
        ch.date: ch.holiday_type
        for ch in CustomHoliday.query.all()
        if ch.holiday_type != "removed"
    }

    eff = get_effective_holidays()
    result = []
    for d, name in eff.items():
        if semester.start_date <= d <= semester.end_date:
            if d in custom_categories:
                htype = custom_categories[d]
            elif is_national_holiday(d):
                htype = "national"
            elif is_tn_state_holiday(d):
                htype = "tn_state"
            else:
                htype = "official"
            result.append(
                {
                    "date": d.isoformat(),
                    "name": name,
                    "type": htype,
                }
            )
    return jsonify(result)


@main_bp.route("/api/leaves")
@login_required
def api_leaves():
    semester = Semester.query.filter_by(user_id=current_user.id).first()
    if not semester:
        return jsonify([])

    leaves = Leave.query.filter_by(semester_id=semester.id).all()
    result = []
    for leave in leaves:
        result.append(
            {
                "id": leave.id,
                "start_date": leave.start_date.isoformat(),
                "end_date": leave.end_date.isoformat(),
                "leave_type": leave.leave_type,
            }
        )
    return jsonify(result)


@main_bp.route("/api/stats")
@login_required
def api_stats():
    semester = Semester.query.filter_by(user_id=current_user.id).first()
    if not semester:
        return jsonify({})

    leaves = Leave.query.filter_by(semester_id=semester.id).all()
    stats = calculate_attendance(semester, leaves)
    return jsonify(stats)
