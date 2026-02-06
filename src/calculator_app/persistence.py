import csv
import sqlite3
from contextlib import closing
from datetime import datetime
from typing import Any, Dict, List, Optional

from .config import DATABASE_PATH


class Persistence:
    """
    Handles SQLite database interactions for calculation history.
    """

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or str(DATABASE_PATH)
        self.init_db()

    def _get_connection(self):
        """Returns a new database connection."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        """Initializes the database schema."""
        with closing(self._get_connection()) as conn:
            with conn:
                # Ensuring the schema matches the requirements
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        operand1 REAL,
                        operation TEXT,
                        operand2 REAL,
                        result REAL,
                        timestamp TEXT
                    )
                """)

    def save_history(
        self,
        operand1: float,
        operation: str,
        operand2: float,
        result: float,
        timestamp: Optional[str] = None,
    ):
        """Saves a calculation to history."""
        if timestamp is None:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with closing(self._get_connection()) as conn:
            with conn:
                conn.execute(
                    """
                    INSERT INTO history
                    (operand1, operation, operand2, result, timestamp)
                    VALUES (?, ?, ?, ?, ?)
                """,
                    (operand1, operation, operand2, result, timestamp),
                )

    def get_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Retrieves calculation history."""
        with closing(self._get_connection()) as conn:
            cursor = conn.execute(
                """SELECT operand1, operation, operand2, result, timestamp
                   FROM history ORDER BY id DESC LIMIT ?""",
                (limit,),
            )
            return [dict(row) for row in cursor.fetchall()]

    def export_to_csv(self, filepath: str) -> bool:
        """Exports history to a CSV file."""
        history = self.get_history(limit=1000)
        if not history:
            return False

        try:
            keys = history[0].keys()
            with open(filepath, "w", newline="", encoding="utf-8") as output_file:
                dict_writer = csv.DictWriter(output_file, fieldnames=keys)
                dict_writer.writeheader()
                dict_writer.writerows(history)
            return True
        except Exception:
            return False

    def close(self):
        """Gracefully close any resources if necessary.
        Since we use context managers for each call, no persistent connection is held.
        """
        pass
