import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional


class RunHistoryStore:
    """
    Stores protocol execution history locally using SQLite.

    This is closer to an on-device application because SQLite is embedded,
    file-based, durable, and does not require a separate database server.
    """

    def __init__(self, db_path: str = "storage/instrument_runs.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_database()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _initialize_database(self):
        """
        Creates the protocol_runs table if it does not already exist.
        """
        with self._connect() as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS protocol_runs (
                    run_id TEXT PRIMARY KEY,
                    protocol_id TEXT NOT NULL,
                    protocol_name TEXT NOT NULL,
                    started_at TEXT NOT NULL,
                    ended_at TEXT,
                    status TEXT NOT NULL,
                    completed_steps INTEGER NOT NULL,
                    total_steps INTEGER NOT NULL,
                    error_message TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )

            connection.commit()

    def create_run_record(
        self, protocol_id: str, protocol_name: str, total_steps: int
    ) -> dict:
        """
        Creates an in-memory run record when a protocol starts.
        """
        now = datetime.now().isoformat(timespec="seconds")
        run_id = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{protocol_id}"

        return {
            "run_id": run_id,
            "protocol_id": protocol_id,
            "protocol_name": protocol_name,
            "started_at": now,
            "ended_at": None,
            "status": "RUNNING",
            "completed_steps": 0,
            "total_steps": total_steps,
            "error_message": None,
            "created_at": now,
        }

    def save_run_record(self, run_record: dict):
        """
        Inserts a new protocol run into SQLite.
        """
        with self._connect() as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                INSERT INTO protocol_runs (
                    run_id,
                    protocol_id,
                    protocol_name,
                    started_at,
                    ended_at,
                    status,
                    completed_steps,
                    total_steps,
                    error_message,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_record["run_id"],
                    run_record["protocol_id"],
                    run_record["protocol_name"],
                    run_record["started_at"],
                    run_record["ended_at"],
                    run_record["status"],
                    run_record["completed_steps"],
                    run_record["total_steps"],
                    run_record["error_message"],
                    run_record["created_at"],
                ),
            )

            connection.commit()

    def update_run_record(
        self,
        run_id: str,
        status: str,
        completed_steps: int,
        error_message: Optional[str] = None,
    ):
        """
        Updates the protocol run when it completes, fails, or is aborted.
        """
        ended_at = datetime.now().isoformat(timespec="seconds")

        with self._connect() as connection:
            cursor = connection.cursor()

            cursor.execute(
                """
                UPDATE protocol_runs
                SET
                    ended_at = ?,
                    status = ?,
                    completed_steps = ?,
                    error_message = ?
                WHERE run_id = ?
                """,
                (
                    ended_at,
                    status,
                    completed_steps,
                    error_message,
                    run_id,
                ),
            )

            connection.commit()

    def get_recent_runs(self, limit: int = 5) -> list[dict]:
        """
        Returns the most recent protocol runs.
        """
        with self._connect() as connection:
            connection.row_factory = sqlite3.Row
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT
                    run_id,
                    protocol_id,
                    protocol_name,
                    started_at,
                    ended_at,
                    status,
                    completed_steps,
                    total_steps,
                    error_message,
                    created_at
                FROM protocol_runs
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (limit,),
            )

            rows = cursor.fetchall()

        return [dict(row) for row in rows]

    def get_run_by_id(self, run_id: str) -> Optional[dict]:
        """
        Returns a single protocol run by ID.
        """
        with self._connect() as connection:
            connection.row_factory = sqlite3.Row
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT
                    run_id,
                    protocol_id,
                    protocol_name,
                    started_at,
                    ended_at,
                    status,
                    completed_steps,
                    total_steps,
                    error_message,
                    created_at
                FROM protocol_runs
                WHERE run_id = ?
                """,
                (run_id,),
            )

            row = cursor.fetchone()

        return dict(row) if row else None
