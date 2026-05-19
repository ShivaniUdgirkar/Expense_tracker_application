import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash

# Database file location
DATABASE = Path(__file__).parent / "expense_tracker.db"


def get_db():
    """Create and return a database connection with proper configuration."""
    conn = sqlite3.connect(DATABASE)
    # Enable foreign key constraints
    conn.execute("PRAGMA foreign_keys = ON")
    # Return rows as dictionary-like objects
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize the database by creating all required tables."""
    with get_db() as conn:
        # Create users table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create expenses table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount INTEGER NOT NULL,
                description TEXT,
                date DATE NOT NULL,
                category TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        ''')

        # Create indexes for performance
        conn.execute('CREATE INDEX IF NOT EXISTS idx_expenses_user_id ON expenses(user_id)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_expenses_date ON expenses(date)')
        conn.execute('CREATE INDEX IF NOT EXISTS idx_expenses_category ON expenses(category)')

        conn.commit()


def seed_db():
    """Insert sample data for development and testing."""
    with get_db() as conn:
        # Check if we already have data to avoid duplicates
        cursor = conn.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] > 0:
            return  # Already seeded

        # Sample users
        sample_users = [
            ("John Doe", "john@example.com", "password123"),
            ("Jane Smith", "jane@example.com", "securepass456"),
        ]

        for name, email, password in sample_users:
            password_hash = generate_password_hash(password)
            conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, password_hash)
            )

        # Get user IDs for foreign key references - order by name for consistency
        user_rows = conn.execute("SELECT id, name FROM users ORDER BY name").fetchall()
        user_ids = {row[1]: row[0] for row in user_rows}  # dict: name -> id

        # Sample expenses
        sample_expenses = [
            # John's expenses
            (user_ids["John Doe"], 1500, "Groceries at supermarket", "2024-01-15", "Food"),
            (user_ids["John Doe"], 5000, "Electricity bill", "2024-01-10", "Bills"),
            (user_ids["John Doe"], 1200, "Movie tickets", "2024-01-14", "Entertainment"),
            (user_ids["John Doe"], 800, "New headphones", "2024-01-16", "Shopping"),
            # Jane's expenses
            (user_ids["Jane Smith"], 3000, "Monthly rent", "2024-01-01", "Housing"),
            (user_ids["Jane Smith"], 800, "Pharmacy", "2024-01-12", "Health"),
            (user_ids["Jane Smith"], 2500, "Weekend trip fuel", "2024-01-13", "Transport"),
            (user_ids["Jane Smith"], 1200, "Weekly groceries", "2024-01-11", "Food"),
        ]

        for user_id, amount, description, date, category in sample_expenses:
            conn.execute(
                '''INSERT INTO expenses (user_id, amount, description, date, category)
                   VALUES (?, ?, ?, ?, ?)''',
                (user_id, amount, description, date, category)
            )

        conn.commit()