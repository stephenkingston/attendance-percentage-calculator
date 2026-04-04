"""Core attendance calculation functions — pure, no framework dependencies."""
from datetime import date, timedelta
import pytz

from app.holidays import ALL_HOLIDAYS

IST = pytz.timezone('Asia/Kolkata')


def get_today_ist():
    """Return today's date in Indian Standard Time."""
    from datetime import datetime
    return datetime.now(IST).date()


def get_weekdays(start_date, end_date):
    """Return sorted list of weekdays (Mon-Fri) in a date range."""
    days = []
    current = start_date
    while current <= end_date:
        if current.weekday() < 5:
            days.append(current)
        current += timedelta(days=1)
    return days


def count_weekdays(start_date, end_date):
    """Count weekdays (Mon-Fri) in a date range. Used for semester validation."""
    return len(get_weekdays(start_date, end_date))


def get_working_days(start_date, end_date, rainy_holidays=None):
    """Return sorted list of working days (weekdays excluding rainy holidays).

    Public holidays are included in the count — they count as attended days.
    Only weekends and rainy holidays are excluded.
    """
    rainy = set(rainy_holidays) if rainy_holidays else set()
    working = []
    current = start_date
    while current <= end_date:
        if current.weekday() < 5 and current not in rainy:
            working.append(current)
        current += timedelta(days=1)
    return working


def count_working_days(start_date, end_date, rainy_holidays=None):
    """Count working days in a date range (weekdays minus rainy holidays)."""
    return len(get_working_days(start_date, end_date, rainy_holidays))


def get_leave_working_days(leave_start, leave_end, working_days):
    """Return the set of working days covered by a leave date range."""
    leave_dates = set()
    current = leave_start
    while current <= leave_end:
        leave_dates.add(current)
        current += timedelta(days=1)
    return set(d for d in working_days if d in leave_dates)


def get_all_personal_leave_days(leaves, working_days, excluded_dates=None):
    """Return set of working days taken as personal leave.

    Weekends, public holidays, and rainy holidays within a leave range
    are excluded from the personal leave count.
    """
    excluded = set(excluded_dates) if excluded_dates else set()
    taken = set()
    for leave in leaves:
        if leave.leave_type == 'personal':
            taken |= get_leave_working_days(leave.start_date, leave.end_date, working_days)
    return taken - excluded


def get_all_rainy_holiday_days(leaves):
    """Return set of dates marked as rainy holidays."""
    rainy = set()
    for leave in leaves:
        if leave.leave_type == 'rainy':
            current = leave.start_date
            while current <= leave.end_date:
                rainy.add(current)
                current += timedelta(days=1)
    return rainy


def calculate_attendance(semester, leaves):
    """Calculate attendance statistics for a semester.

    Returns a dict with:
        - working_days: list of all working days in semester
        - days_elapsed: working days from start to today
        - days_attended: days_elapsed minus personal leave days
        - attendance_percentage: float
        - personal_leaves_taken: count
        - remaining_leaves: how many more days can be taken off
        - is_below_threshold: bool
        - total_working_days: count
        - current_date: today's date in IST
    """
    rainy_days = get_all_rainy_holiday_days(leaves)
    working_days = get_working_days(semester.start_date, semester.end_date, rainy_days)
    today = get_today_ist()

    # Public holidays + rainy holidays that fall on weekdays should not
    # count as personal leave days if they overlap with a leave range.
    holidays_in_range = set()
    for d in ALL_HOLIDAYS:
        if semester.start_date <= d <= semester.end_date and d.weekday() < 5:
            holidays_in_range.add(d)
    excluded_from_leaves = holidays_in_range | rainy_days

    # Clamp today to semester range for elapsed calculation
    effective_today = min(today, semester.end_date)
    effective_today = max(effective_today, semester.start_date)

    days_elapsed = [d for d in working_days if d <= effective_today]
    personal_leave_days = get_all_personal_leave_days(leaves, working_days, excluded_from_leaves)
    personal_leaves_in_elapsed = personal_leave_days & set(days_elapsed)

    days_attended = len(days_elapsed) - len(personal_leaves_in_elapsed)
    days_elapsed_count = len(days_elapsed)

    if days_elapsed_count > 0:
        attendance_percentage = (days_attended / days_elapsed_count) * 100
    else:
        attendance_percentage = 100.0  # semester hasn't started yet

    total_personal_leaves = len(personal_leave_days & set(working_days))
    future_personal_leaves = len(personal_leave_days - set(days_elapsed))
    max_allowed = 15  # 25% of 60
    remaining = max(0, max_allowed - total_personal_leaves)

    return {
        'working_days': working_days,
        'total_working_days': len(working_days),
        'days_elapsed': days_elapsed_count,
        'days_attended': days_attended,
        'attendance_percentage': round(attendance_percentage, 1),
        'personal_leaves_taken': total_personal_leaves,
        'future_personal_leaves': future_personal_leaves,
        'remaining_leaves': remaining,
        'is_below_threshold': attendance_percentage < 75.0,
        'current_date': today,
    }


def count_leave_working_days(leave_start, leave_end, excluded_dates=None):
    """Count actual working days in a leave range, excluding weekends and holidays."""
    excluded = set(excluded_dates) if excluded_dates else set()
    count = 0
    current = leave_start
    while current <= leave_end:
        if current.weekday() < 5 and current not in excluded:
            count += 1
        current += timedelta(days=1)
    return count


def check_leave_overlap(new_start, new_end, existing_leaves, exclude_id=None):
    """Check if a new leave overlaps with existing leaves. Returns True if overlap found."""
    new_dates = set()
    current = new_start
    while current <= new_end:
        new_dates.add(current)
        current += timedelta(days=1)

    for leave in existing_leaves:
        if exclude_id and leave.id == exclude_id:
            continue
        existing = set()
        current = leave.start_date
        while current <= leave.end_date:
            existing.add(current)
            current += timedelta(days=1)
        if new_dates & existing:
            return True
    return False
