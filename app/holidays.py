"""Pre-loaded holiday data for Indian national and Tamil Nadu state holidays.

NOTE: Islamic holidays (Eid, Bakrid, Muharram) shift ~11 days earlier each year
and depend on moon sightings. Verify these dates annually against the Tamil Nadu
government's official G.O. notification.
"""
from datetime import date

# Indian National Gazetted Holidays 2025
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

# Indian National Gazetted Holidays 2026 (provisional)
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

# Tamil Nadu State Holidays 2025 (additional beyond national)
TN_STATE_HOLIDAYS_2025 = {
    date(2025, 1, 14): "Pongal",
    date(2025, 1, 15): "Thiruvalluvar Day",
    date(2025, 1, 16): "Uzhavar Thirunal",
    date(2025, 4, 14): "Tamil New Year (Puthandu)",
    date(2025, 8, 27): "Vinayaka Chaturthi",
    date(2025, 10, 13): "Ayudha Puja",
}

# Tamil Nadu State Holidays 2026 (provisional)
TN_STATE_HOLIDAYS_2026 = {
    date(2026, 1, 14): "Pongal",
    date(2026, 1, 15): "Thiruvalluvar Day",
    date(2026, 1, 16): "Uzhavar Thirunal",
    date(2026, 4, 14): "Tamil New Year (Puthandu)",
}

# Combined holiday sets
NATIONAL_HOLIDAYS = {**NATIONAL_HOLIDAYS_2025, **NATIONAL_HOLIDAYS_2026}
TN_STATE_HOLIDAYS = {**TN_STATE_HOLIDAYS_2025, **TN_STATE_HOLIDAYS_2026}
ALL_HOLIDAYS = {**NATIONAL_HOLIDAYS, **TN_STATE_HOLIDAYS}


def is_holiday(d):
    """Check if a date is a public holiday."""
    return d in ALL_HOLIDAYS


def get_holiday_name(d):
    """Get the name of a holiday, or None."""
    return ALL_HOLIDAYS.get(d)


def get_holidays_in_range(start_date, end_date):
    """Return dict of {date: name} for all holidays in the given range."""
    return {
        d: name for d, name in ALL_HOLIDAYS.items()
        if start_date <= d <= end_date
    }


def is_national_holiday(d):
    return d in NATIONAL_HOLIDAYS


def is_tn_state_holiday(d):
    return d in TN_STATE_HOLIDAYS
