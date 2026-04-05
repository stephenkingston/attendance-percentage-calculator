"""
Migration: Per-user semesters → Single global semester.

Changes:
  - leaves table: add user_id column (populated from semester→user_id relationship)
  - semesters table: remove user_id, add created_by
"""

import sqlite3
import sys
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "instance", "attendance.db")


def migrate():
    if not os.path.exists(DB_PATH):
        print(f"Database not found at {DB_PATH}. Nothing to migrate.")
        print("The app will create a fresh DB on next startup.")
        return

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = OFF")
    cur = conn.cursor()

    # ── 1. Add user_id to leaves (if not already present) ─────────────────
    cols = [row[1] for row in cur.execute("PRAGMA table_info(leaves)").fetchall()]
    if "user_id" not in cols:
        print("Adding user_id column to leaves table...")
        cur.execute("ALTER TABLE leaves ADD COLUMN user_id INTEGER")

        # Populate user_id from the semester's user_id
        cur.execute(
            """
            UPDATE leaves
            SET user_id = (
                SELECT s.user_id FROM semesters s WHERE s.id = leaves.semester_id
            )
        """
        )
        updated = cur.rowcount
        print(f"  Populated user_id for {updated} leave(s).")
    else:
        print("leaves.user_id already exists — skipping.")

    # ── 2. Rebuild semesters table (remove user_id, add created_by) ───────
    cols = [row[1] for row in cur.execute("PRAGMA table_info(semesters)").fetchall()]
    if "user_id" in cols:
        print("Rebuilding semesters table (removing user_id, adding created_by)...")

        # Keep only one semester (most recent)
        rows = cur.execute(
            "SELECT id, user_id, name, start_date, end_date, created_at "
            "FROM semesters ORDER BY id DESC"
        ).fetchall()

        if len(rows) > 1:
            # Keep only the latest
            keep_id = rows[0][0]
            print(
                f"  Multiple semesters found — keeping id={keep_id}, deleting others."
            )
            cur.execute("DELETE FROM semesters WHERE id != ?", (keep_id,))
            # Re-point orphaned leaves
            cur.execute(
                "UPDATE leaves SET semester_id = ? WHERE semester_id != ?",
                (keep_id, keep_id),
            )

        # Get the kept row
        row = cur.execute(
            "SELECT id, user_id, name, start_date, end_date, created_at FROM semesters"
        ).fetchone()

        cur.execute("DROP TABLE semesters")
        cur.execute(
            """
            CREATE TABLE semesters (
                id INTEGER PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                start_date DATE NOT NULL,
                end_date DATE NOT NULL,
                created_by INTEGER REFERENCES users(id),
                created_at DATETIME
            )
        """
        )
        if row:
            cur.execute(
                "INSERT INTO semesters (id, name, start_date, end_date, created_by, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (row[0], row[2], row[3], row[4], row[1], row[5]),
            )
            print(f"  Migrated semester '{row[2]}' (created_by user_id={row[1]}).")
        else:
            print("  No semesters to migrate.")
    elif "created_by" not in cols:
        print("Adding created_by column to semesters table...")
        cur.execute("ALTER TABLE semesters ADD COLUMN created_by INTEGER")
    else:
        print("semesters table already migrated — skipping.")

    conn.execute("PRAGMA foreign_keys = ON")
    conn.commit()
    conn.close()
    print("Migration complete!")


if __name__ == "__main__":
    migrate()
