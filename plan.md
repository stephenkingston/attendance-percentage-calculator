# Attendance Percentage Calculator — Implementation Plan

## Context

A web-based per-semester attendance calculator for students. The only existing file is `requirements.md`. The entire application needs to be built from scratch. Students need to track leaves across a 60-working-day semester, see their attendance percentage, and know how many more days they can take off (minimum 75% attendance required).

---

## Technology Stack

- **Backend:** Python Flask (lightweight, fits the small scope)
- **Database:** SQLite via Flask-SQLAlchemy (zero setup, sufficient for this scale)
- **Auth:** Flask-Login + Flask-Bcrypt (session-based, bcrypt hashing)
- **Forms:** Flask-WTF (CSRF protection, validation)
- **Frontend:** Jinja2 templates + vanilla JS + Flatpickr (date range picker)
- **Timezone:** pytz for IST
- **Deployment:** Gunicorn + Nginx on Oracle server

---

## File Structure

```
attendance-percentage-calculator/
├── requirements.txt
├── config.py
├── run.py
├── .gitignore
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── models.py            # User, Semester, Leave models
│   ├── auth.py              # Signup/login/logout blueprint
│   ├── routes.py            # Dashboard, leave management, API blueprint
│   ├── holidays.py          # Indian national + Tamil Nadu holidays 2025-2026
│   ├── attendance.py        # Pure attendance calculation functions
│   ├── templates/
│   │   ├── base.html        # Layout, nav, flash messages
│   │   ├── login.html
│   │   ├── signup.html
│   │   └── dashboard.html   # Calendar + leave form + stats cards
│   └── static/
│       ├── css/style.css
│       └── js/app.js        # Flatpickr init, AJAX calls
├── instance/                # SQLite DB (gitignored, created at runtime)
└── deploy/
    ├── nginx.conf
    ├── attendance.service   # systemd unit
    └── deploy.sh
```

---

## Database Schema

**users** — id, username (unique), password_hash, created_at

**semesters** — id, user_id (FK), name, start_date, end_date, created_at

**leaves** — id, semester_id (FK), start_date, end_date, leave_type (`personal` or `rainy`), created_at

Holidays are stored in `holidays.py` (not the DB) for easy annual updates.

---

## Core Attendance Logic (`attendance.py`)

Pure functions, no framework dependencies:

1. Compute working days = all dates in semester range minus weekends minus holidays minus rainy holidays
2. Validate working days count == 60 at semester creation
3. `days_elapsed` = working days from semester start to today (IST)
4. `days_attended` = days_elapsed minus personal leave days in elapsed period
5. `attendance_percentage` = (days_attended / days_elapsed) * 100
6. `max_leaves_allowed` = 15 (25% of 60)
7. `remaining_leaves` = max_leaves_allowed - personal_leaves_taken
8. `is_below_threshold` = attendance_percentage < 75%

---

## Routes

| Method | Path | Purpose |
|--------|------|---------|
| GET/POST | `/signup` | Register new user |
| GET/POST | `/login` | Authenticate user |
| POST | `/logout` | End session |
| GET | `/` | Redirect to dashboard or login |
| GET | `/dashboard` | Main view (calendar + stats) |
| POST | `/semester/create` | Create semester with date range |
| POST | `/leave/add` | Add leave (personal or rainy) |
| POST | `/leave/delete/<id>` | Remove a leave |
| GET | `/api/holidays` | JSON list of holidays |
| GET | `/api/leaves` | JSON list of user's leaves |
| GET | `/api/stats` | JSON attendance statistics |

---

## Dashboard UI

Three sections:
1. **Semester info bar** — name, dates, or creation form if none exists
2. **Calendar + leave entry** — Flatpickr inline calendar with color-coded dates (holidays blue/orange, leaves red, rainy holidays purple, weekends grayed). Date range picker + leave type selector below.
3. **Stats cards** — Attendance % (green/red if below 75%), days attended/elapsed, leaves remaining

---

## Implementation Phases

### Phase 1: Scaffolding
- Create directory structure, `requirements.txt`, `config.py`, `run.py`, `.gitignore`, `app/__init__.py`

### Phase 2: Data Layer
- `models.py` — User (with password hashing), Semester, Leave
- `holidays.py` — National + Tamil Nadu holidays for 2025-2026
- `attendance.py` — Calculation functions

### Phase 3: Authentication
- `auth.py` — signup, login, logout routes
- `login.html`, `signup.html` templates
- Flask-Login user loader

### Phase 4: Core Application
- `routes.py` — dashboard, semester CRUD, leave CRUD, API endpoints
- `dashboard.html` — main view with calendar and stats

### Phase 5: Frontend
- `style.css` — all styles with CSS custom properties
- `app.js` — Flatpickr init, AJAX for leave add/delete, stats refresh

### Phase 6: Deployment
- `deploy/nginx.conf`, `deploy/attendance.service`, `deploy/deploy.sh`

---

## Key Design Decisions

- **Holidays in code, not DB** — change once/year, version-controlled
- **Flatpickr over FullCalendar** — 15KB vs 80KB+, date ranges built-in
- **SQLite** — zero maintenance, adequate for low-traffic student tool
- **IST via pytz** — `datetime.now(pytz.timezone('Asia/Kolkata')).date()`
- **Overlap detection** — reject overlapping leave date ranges
- **Rainy holidays** — treated as non-working days (same as public holidays); when added, semester working day count decreases and a warning is shown

---

## Verification

1. Run `python run.py` locally and verify:
   - Signup creates a new user and redirects to login
   - Login authenticates and shows empty dashboard
   - Semester creation enforces 60 working days
   - Adding a leave updates the calendar and stats
   - Attendance percentage turns red when below 75%
   - "Leaves remaining" counts down correctly
   - Holidays and weekends are excluded from working days
   - Current date displays in IST
2. Run unit tests for `attendance.py` calculation functions
