"""Pre-loaded holiday data for Indian national and Tamil Nadu state holidays.

NOTE: Islamic holidays (Eid, Bakrid, Muharram) shift ~11 days earlier each year
and depend on moon sightings. Verify these dates annually against the Tamil Nadu
government's official G.O. notification.
"""

from datetime import date

# ── Indian National Gazetted Holidays ────────────────────────────────────────

NATIONAL_HOLIDAYS_2025 = {
    date(2025, 1, 26): "Republic Day",
    date(2025, 3, 14): "Holi",
    date(2025, 3, 31): "Id-ul-Fitr (Eid)",
    date(2025, 4, 18): "Good Friday",
    date(2025, 5, 12): "Buddha Purnima",
    date(2025, 6, 7): "Id-ul-Zuha (Bakrid)",
    date(2025, 7, 7): "Muharram",
    date(2025, 8, 15): "Independence Day",
    date(2025, 8, 16): "Janmashtami",
    date(2025, 10, 2): "Mahatma Gandhi Jayanti",
    date(2025, 10, 20): "Deepavali",
    date(2025, 11, 5): "Guru Nanak's Birthday",
    date(2025, 12, 25): "Christmas Day",
}

NATIONAL_HOLIDAYS_2026 = {
    date(2026, 1, 26): "Republic Day",
    date(2026, 3, 3): "Holi",
    date(2026, 3, 20): "Id-ul-Fitr (Eid)",
    date(2026, 4, 3): "Good Friday",
    date(2026, 5, 1): "Buddha Purnima",
    date(2026, 5, 27): "Id-ul-Zuha (Bakrid)",
    date(2026, 8, 15): "Independence Day",
    date(2026, 8, 26): "Muharram",
    date(2026, 9, 4): "Janmashtami",
    date(2026, 10, 2): "Mahatma Gandhi Jayanti",
    date(2026, 10, 21): "Dussehra (Vijay Dashami)",
    date(2026, 11, 9): "Deepavali",
    date(2026, 11, 24): "Guru Nanak's Birthday",
    date(2026, 12, 25): "Christmas Day",
}

NATIONAL_HOLIDAYS_2027 = {
    date(2027, 1, 26): "Republic Day",
    date(2027, 3, 10): "Id-ul-Fitr (Eid)",
    date(2027, 3, 22): "Holi",
    date(2027, 3, 26): "Good Friday",
    date(2027, 5, 20): "Buddha Purnima",
    date(2027, 5, 17): "Id-ul-Zuha (Bakrid)",
    date(2027, 8, 15): "Independence Day",
    date(2027, 8, 16): "Muharram",
    date(2027, 8, 25): "Janmashtami",
    date(2027, 10, 2): "Mahatma Gandhi Jayanti",
    date(2027, 10, 10): "Dussehra (Vijay Dashami)",
    date(2027, 10, 29): "Deepavali",
    date(2027, 11, 14): "Guru Nanak's Birthday",
    date(2027, 12, 25): "Christmas Day",
}

NATIONAL_HOLIDAYS_2028 = {
    date(2028, 1, 26): "Republic Day",
    date(2028, 2, 27): "Id-ul-Fitr (Eid)",
    date(2028, 3, 11): "Holi",
    date(2028, 4, 14): "Good Friday",
    date(2028, 5, 6): "Id-ul-Zuha (Bakrid)",
    date(2028, 5, 9): "Buddha Purnima",
    date(2028, 8, 5): "Muharram",
    date(2028, 8, 13): "Janmashtami",
    date(2028, 8, 15): "Independence Day",
    date(2028, 9, 28): "Dussehra (Vijay Dashami)",
    date(2028, 10, 2): "Mahatma Gandhi Jayanti",
    date(2028, 10, 17): "Deepavali",
    date(2028, 11, 2): "Guru Nanak's Birthday",
    date(2028, 12, 25): "Christmas Day",
}

NATIONAL_HOLIDAYS_2029 = {
    date(2029, 1, 26): "Republic Day",
    date(2029, 2, 15): "Id-ul-Fitr (Eid)",
    date(2029, 3, 1): "Holi",
    date(2029, 3, 30): "Good Friday",
    date(2029, 4, 25): "Id-ul-Zuha (Bakrid)",
    date(2029, 5, 27): "Buddha Purnima",
    date(2029, 7, 26): "Muharram",
    date(2029, 8, 2): "Janmashtami",
    date(2029, 8, 15): "Independence Day",
    date(2029, 9, 18): "Dussehra (Vijay Dashami)",
    date(2029, 10, 2): "Mahatma Gandhi Jayanti",
    date(2029, 10, 6): "Milad-un-Nabi",
    date(2029, 11, 7): "Deepavali",
    date(2029, 11, 22): "Guru Nanak's Birthday",
    date(2029, 12, 25): "Christmas Day",
}

# ── Tamil Nadu State Holidays (additional beyond national) ───────────────────

TN_STATE_HOLIDAYS_2025 = {
    date(2025, 1, 14): "Pongal",
    date(2025, 1, 15): "Thiruvalluvar Day",
    date(2025, 1, 16): "Uzhavar Thirunal",
    date(2025, 3, 30): "Ugadi",
    date(2025, 4, 14): "Tamil New Year (Puthandu)",
    date(2025, 8, 27): "Vinayaka Chaturthi",
    date(2025, 10, 13): "Ayudha Puja",
}

TN_STATE_HOLIDAYS_2026 = {
    date(2026, 1, 14): "Pongal",
    date(2026, 1, 15): "Thiruvalluvar Day",
    date(2026, 1, 16): "Uzhavar Thirunal",
    date(2026, 3, 19): "Ugadi",
    date(2026, 4, 14): "Tamil New Year (Puthandu)",
}

TN_STATE_HOLIDAYS_2027 = {
    date(2027, 1, 14): "Pongal",
    date(2027, 1, 15): "Thiruvalluvar Day",
    date(2027, 1, 16): "Uzhavar Thirunal",
    date(2027, 3, 9): "Ugadi",
    date(2027, 4, 14): "Tamil New Year (Puthandu)",
    date(2027, 9, 16): "Vinayaka Chaturthi",
    date(2027, 10, 9): "Ayudha Puja",
}

TN_STATE_HOLIDAYS_2028 = {
    date(2028, 1, 14): "Pongal",
    date(2028, 1, 15): "Thiruvalluvar Day",
    date(2028, 1, 16): "Uzhavar Thirunal",
    date(2028, 3, 27): "Ugadi",
    date(2028, 4, 14): "Tamil New Year (Puthandu)",
    date(2028, 9, 3): "Vinayaka Chaturthi",
    date(2028, 9, 27): "Ayudha Puja",
}

TN_STATE_HOLIDAYS_2029 = {
    date(2029, 1, 14): "Pongal",
    date(2029, 1, 15): "Thiruvalluvar Day",
    date(2029, 1, 16): "Uzhavar Thirunal",
    date(2029, 3, 17): "Ugadi",
    date(2029, 4, 14): "Tamil New Year (Puthandu)",
    date(2029, 8, 24): "Vinayaka Chaturthi",
    date(2029, 9, 17): "Ayudha Puja",
}

# ── Combined holiday sets ────────────────────────────────────────────────────

NATIONAL_HOLIDAYS = {
    **NATIONAL_HOLIDAYS_2025,
    **NATIONAL_HOLIDAYS_2026,
    **NATIONAL_HOLIDAYS_2027,
    **NATIONAL_HOLIDAYS_2028,
    **NATIONAL_HOLIDAYS_2029,
}
TN_STATE_HOLIDAYS = {
    **TN_STATE_HOLIDAYS_2025,
    **TN_STATE_HOLIDAYS_2026,
    **TN_STATE_HOLIDAYS_2027,
    **TN_STATE_HOLIDAYS_2028,
    **TN_STATE_HOLIDAYS_2029,
}
ALL_HOLIDAYS = {**NATIONAL_HOLIDAYS, **TN_STATE_HOLIDAYS}


def is_holiday(d):
    """Check if a date is a public holiday."""
    return d in ALL_HOLIDAYS


def get_holiday_name(d):
    """Get the name of a holiday, or None."""
    return ALL_HOLIDAYS.get(d)


def get_holidays_in_range(start_date, end_date):
    """Return dict of {date: name} for all holidays in the given range."""
    return {d: name for d, name in ALL_HOLIDAYS.items() if start_date <= d <= end_date}


def is_national_holiday(d):
    return d in NATIONAL_HOLIDAYS


def is_tn_state_holiday(d):
    return d in TN_STATE_HOLIDAYS


def get_effective_holidays():
    """Return the effective holiday dict, merging hardcoded holidays with DB overrides.

    Admin-added 'official' holidays are included.
    Hardcoded holidays marked as 'removed' are excluded.
    """
    from app.models import CustomHoliday

    effective = dict(ALL_HOLIDAYS)

    custom = CustomHoliday.query.all()
    for ch in custom:
        if ch.holiday_type == "removed":
            effective.pop(ch.date, None)
        else:
            # 'national', 'tn_state', or 'official' — all are additions
            effective[ch.date] = ch.name

    return effective
