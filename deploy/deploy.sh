#!/bin/bash
set -e

PROJECT_DIR="/home/stephen/Downloads/attendance-percentage-calculator"

echo "=== Attendance Calculator Deployment ==="

# Sync dependencies
echo "Syncing dependencies..."
cd "$PROJECT_DIR"
uv sync

# Initialize database
echo "Initializing database..."
uv run python -c "from app import create_app; app = create_app(); print('Database initialized.')"

# Install systemd service
echo "Installing systemd service..."
sudo cp "$PROJECT_DIR/deploy/attendance.service" /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable attendance
sudo systemctl restart attendance

echo "=== Deployment complete! ==="
echo "The app is running on http://127.0.0.1:8000"
echo "Configure nginx to proxy to this address."
