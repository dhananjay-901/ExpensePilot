import os
import sqlite3
from contextlib import contextmanager

DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expenses.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS expenses (
    id          INTEGER     PRIMARY KEY AUTOINCREMENT,
    spent_on    TEXT        NOT NULL,  -- YYYY-MM-DD
    amount      INTEGER     NOT NULL CHECK (amount >= 0), --paise, never float
    category    TEXT        NOT NULL,
    description TEXT        NOT NULL DEFAULT '',
    deleted_at  TEXT
);
CREATE INDEX IF NOT EXISTS idx_expenses_spent_on ON expenses(spent_on);
"""

@contextmanager
def connect(path):
    """open the database, commit on success, roll back on error, always close"""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row #access columns by name
    try: 
        conn.executescript(SCHEMA) #ensure schema exists
        columns = {row["name"] for row in conn.execute("PRAGMA table_info(expenses)")}
        if "deleted_at" not in columns:
            conn.execute("ALTER TABLE expenses ADD COLUMN deleted_at TEXT")
        with conn:
            yield conn
    finally:
        conn.close()

def add_expense(conn, spent_on, amount, category, description):
    """add a new expense to the database"""
    curr = conn.execute(
        "INSERT INTO expenses (spent_on, amount, category, description) "
        "VALUES (?, ?, ?, ?)",
        (spent_on, amount, category, description),
    )
    return curr.lastrowid

def list_expenses(conn, month=None, include_deleted=False):
    conditions, args = [], []
    if month:
        conditions.append("substr(spent_on, 1, 7) = ?")
        args.append(month)
    if not include_deleted:
        conditions.append("deleted_at IS NULL")
    where = f" WHERE {' AND '.join(conditions)}" if conditions else ""
    sql = "SELECT * FROM expenses" + where + " ORDER BY spent_on DESC, id DESC"
    return [dict(row) for row in conn.execute(sql, args)]

def delete_expense(conn, expense_id):
    cur = conn.execute(
        "UPDATE expenses SET deleted_at = CURRENT_TIMESTAMP "
        "WHERE id = ? AND deleted_at IS NULL",
        (expense_id,),
    )
    return cur.rowcount == 1

'''explanation for viewers - never build sql with f strings from user input the ? placeholders send values seperately from the command.
with conn does not close the connection - it only commits or rolls back which is why finally conn.close is there'''