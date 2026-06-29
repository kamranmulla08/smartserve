"""
Anya AI Assistant - Finance Tracker Module
=============================================
A simple side feature: track income and expenses by voice or text,
and ask Anya for summaries. Uses a local SQLite database - your
financial data never leaves your laptop.

Voice examples:
  "Anya, log an expense of 500 rupees for groceries"
  "Anya, I earned 2000 rupees from freelance work"
  "Anya, what's my balance this month?"
"""

import datetime
import sqlite3
from pathlib import Path

from logger import get_logger

log = get_logger(__name__)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "finance.db"


def _get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
            amount REAL NOT NULL,
            category TEXT,
            note TEXT,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn


class FinanceTracker:
    def add_income(self, amount: float, category: str = "general", note: str = "") -> str:
        return self._add_transaction("income", amount, category, note)

    def add_expense(self, amount: float, category: str = "general", note: str = "") -> str:
        return self._add_transaction("expense", amount, category, note)

    def _add_transaction(self, ttype: str, amount: float, category: str, note: str) -> str:
        if amount <= 0:
            return "That amount doesn't look right - it should be a positive number."

        try:
            conn = _get_connection()
            conn.execute(
                "INSERT INTO transactions (type, amount, category, note, created_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (ttype, amount, category, note, datetime.datetime.now().isoformat()),
            )
            conn.commit()
            conn.close()
            log.info(f"Logged {ttype}: {amount} ({category})")
            return f"Got it - logged {ttype} of {amount:.2f} under {category}."
        except sqlite3.Error as e:
            log.error(f"Database error while adding transaction: {e}")
            return "I couldn't save that - there was a database error. Check the logs."

    def get_summary(self, period: str = "month") -> str:
        """period: 'today', 'week', or 'month'"""
        try:
            conn = _get_connection()
            cursor = conn.cursor()

            now = datetime.datetime.now()
            if period == "today":
                start = now.replace(hour=0, minute=0, second=0).isoformat()
            elif period == "week":
                start = (now - datetime.timedelta(days=now.weekday())).replace(
                    hour=0, minute=0, second=0
                ).isoformat()
            else:  # month
                start = now.replace(day=1, hour=0, minute=0, second=0).isoformat()

            cursor.execute(
                "SELECT type, SUM(amount) FROM transactions "
                "WHERE created_at >= ? GROUP BY type",
                (start,),
            )
            rows = dict(cursor.fetchall())
            conn.close()

            income = rows.get("income", 0.0)
            expense = rows.get("expense", 0.0)
            balance = income - expense

            return (
                f"This {period}: income {income:.2f}, expenses {expense:.2f}, "
                f"net balance {balance:.2f}."
            )
        except sqlite3.Error as e:
            log.error(f"Database error while getting summary: {e}")
            return "I couldn't read your finance summary - there was a database error."


finance_tracker = FinanceTracker()
