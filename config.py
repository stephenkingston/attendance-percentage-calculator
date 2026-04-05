import os


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'sqlite:///' + os.path.join(BASE_DIR, 'instance', 'attendance.db')
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    IST_TIMEZONE = 'Asia/Kolkata'
    TOTAL_WORKING_DAYS = 60
    MIN_ATTENDANCE_PERCENT = 75.0
    MAX_ALLOWED_LEAVES = 15  # 25% of 60
