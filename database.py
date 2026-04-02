import sqlite3
import logging
from datetime import datetime
from config import DB_PATH

logger = logging.getLogger(__name__)


class Database:
    def __init__(self):
        self.path = DB_PATH
        self._init_db()

    def _connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS videos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT UNIQUE NOT NULL,
                    source_url TEXT,
                    filepath TEXT,
                    title TEXT,
                    schedule_time TEXT,
                    status TEXT DEFAULT 'pending',
                    upload_url TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
        logger.info("Database initialized.")

    def add_video(self, job_id, source_url, filepath, title, schedule_time: datetime):
        with self._connect() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO videos
                   (job_id, source_url, filepath, title, schedule_time, status)
                   VALUES (?, ?, ?, ?, ?, 'pending')""",
                (job_id, source_url, filepath, title, schedule_time.strftime("%Y-%m-%d %H:%M:%S"))
            )
            conn.commit()

    def update_status(self, job_id, status, upload_url=None):
        with self._connect() as conn:
            conn.execute(
                "UPDATE videos SET status=?, upload_url=? WHERE job_id=?",
                (status, upload_url, job_id)
            )
            conn.commit()

    def cancel_video(self, job_id):
        self.update_status(job_id, "cancelled")

    def get_pending_videos(self):
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM videos WHERE status IN ('pending', 'uploading') ORDER BY schedule_time"
            ).fetchall()
            return [dict(r) for r in rows]

    def get_all_videos(self, limit=20):
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM videos ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]
