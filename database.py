
import sqlite3

from streamlit import cursor


DB_NAME = "expenses.db"


def get_connection():
    """Create a connection to the SQLite database."""
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    """Create the expenses table if it does not exist."""

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL,
            currency TEXT NOT NULL DEFAULT 'EGP',
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            date TEXT,
            needs_clarification INTEGER NOT NULL DEFAULT 0,
            clarification_question TEXT,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()

def save_expense(expense):
    """Save one expense to the database."""

    connection = get_connection()

    connection.execute("""
        INSERT INTO expenses (
            amount,
            currency,
            category,
            description,
            date,
            needs_clarification,
            clarification_question,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        expense.amount,
        expense.currency,
        expense.category,
        expense.description,
        expense.date,
        int(expense.needs_clarification),
        expense.clarification_question,
        "needs_clarification" if expense.needs_clarification else "pending"
    ))

    connection.commit()
    connection.close()
def get_all_expenses():
    """Retrieve all expenses from the database."""

    connection = get_connection()

    expenses = connection.execute("""
        SELECT * FROM expenses
        ORDER BY created_at DESC
    """).fetchall()

    connection.close()

    return [dict(expense) for expense in expenses]


def update_expense_status(expense_id, status):
    """Update the status of an expense."""

    connection = get_connection()

    connection.execute("""
        UPDATE expenses
        SET status = ?
        WHERE id = ?
    """, (status, expense_id))

    connection.commit()
    connection.close()


def update_expense_amount(expense_id, amount):
    """Update an expense amount after clarification."""
    if amount <= 0:
        raise ValueError("Expense amount must be greater than zero")
    connection = get_connection()

    cursor = connection.execute("""
    UPDATE expenses
    SET
        amount = ?,
        needs_clarification = 0,
        clarification_question = NULL,
        status = 'pending'
    WHERE id = ?
    """, (amount, expense_id))

    if cursor.rowcount == 0:
        connection.close()
        raise ValueError(f"Expense with ID {expense_id} was not found")

    connection.commit()
    connection.close()