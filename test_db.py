#!/usr/bin/env python3
"""
Test script to verify the database implementation works correctly.
"""

import sys
import os

# Add the current directory to the path so we can import the database module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db import get_db, init_db, seed_db

def test_get_db():
    """Test that get_db returns a proper connection."""
    print("Testing get_db...")
    conn = get_db()
    assert conn is not None, "Connection should not be None"
    assert hasattr(conn, 'execute'), "Connection should have execute method"
    print("PASS: get_db works correctly")
    conn.close()

def test_init_db():
    """Test that init_db creates tables correctly."""
    print("Testing init_db...")
    # Remove existing database if any
    import os
    db_path = os.path.join(os.path.dirname(__file__), 'database', 'expense_tracker.db')
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except PermissionError:
            # If we can't delete it, wait a moment and try again
            time.sleep(0.1)
            try:
                os.remove(db_path)
            except PermissionError:
                # If still can't delete, continue anyway
                pass

    init_db()

    # Check that tables were created
    conn = get_db()
    cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]

    assert 'users' in tables, "Users table should exist"
    assert 'expenses' in tables, "Expenses table should exist"
    print("PASS: Tables created: " + str(tables))

    # Check indexes
    cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='index'")
    indexes = [row[0] for row in cursor.fetchall()]
    expected_indexes = ['idx_expenses_user_id', 'idx_expenses_date', 'idx_expenses_category']
    for idx in expected_indexes:
        assert idx in indexes, "Index " + idx + " should exist"
    index_list = [idx for idx in indexes if idx.startswith('idx_')]
    print("PASS: Indexes created: " + str(index_list))

    conn.close()

def test_seed_db():
    """Test that seed_db inserts sample data correctly."""
    print("Testing seed_db...")
    # Start with a fresh database
    import os
    import time
    db_path = os.path.join(os.path.dirname(__file__), 'database', 'expense_tracker.db')
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except PermissionError:
            # If we can't delete it, wait a moment and try again
            time.sleep(0.1)
            try:
                os.remove(db_path)
            except PermissionError:
                # If still can't delete, continue anyway (might be handled by the functions)
                pass

    init_db()  # Create tables first
    seed_db()  # Then seed data

    conn = get_db()
    try:
        # Check users
        cursor = conn.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        assert user_count == 2, "Should have 2 users, got " + str(user_count)

        # Check specific user
        cursor = conn.execute("SELECT email FROM users WHERE email = ?", ("john@example.com",))
        user = cursor.fetchone()
        assert user is not None, "Should find John's email"
        assert user[0] == "john@example.com", "Expected john@example.com, got " + user[0]

        # Check expenses
        cursor = conn.execute("SELECT COUNT(*) FROM expenses")
        expense_count = cursor.fetchone()[0]
        assert expense_count == 8, "Should have 8 expenses, got " + str(expense_count)

        # Check a specific expense
        cursor = conn.execute("SELECT description FROM expenses WHERE description = ?", ("Groceries at supermarket",))
        expense = cursor.fetchone()
        assert expense is not None, "Should find groceries expense"
        assert expense[0] == "Groceries at supermarket", "Expected groceries description, got " + expense[0]

        # Check foreign key constraint works
        cursor = conn.execute("SELECT user_id FROM expenses WHERE description = ?", ("Groceries at supermarket",))
        user_id = cursor.fetchone()[0]
        cursor = conn.execute("SELECT name FROM users WHERE id = ?", (user_id,))
        user_name = cursor.fetchone()[0]
        assert user_name == "John Doe", "Expected John Doe, got " + user_name

        print("PASS: Seed data inserted correctly")
    finally:
        conn.close()

def test_foreign_key_constraint():
    """Test that foreign key constraints are enforced."""
    print("Testing foreign key constraints...")
    import os
    import sqlite3
    import time
    db_path = os.path.join(os.path.dirname(__file__), 'database', 'expense_tracker.db')
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except PermissionError:
            # If we can't delete it, wait a moment and try again
            time.sleep(0.1)
            try:
                os.remove(db_path)
            except PermissionError:
                # If still can't delete, continue anyway
                pass

    init_db()

    conn = get_db()
    try:
        # Try to insert an expense with a non-existent user_id
        conn.execute(
            "INSERT INTO expenses (user_id, amount, description, date, category) VALUES (?, ?, ?, ?, ?)",
            (999, 1000, "Test expense", "2024-01-01", "Test")
        )
        conn.commit()
        assert False, "Should have failed due to foreign key constraint"
    except sqlite3.IntegrityError as e:
        # This is expected
        print("PASS: Foreign key constraint properly enforced")
    finally:
        conn.close()

if __name__ == "__main__":
    print("Running database tests...\n")

    try:
        test_get_db()
        test_init_db()
        test_seed_db()
        test_foreign_key_constraint()
        print("\nAll tests passed!")
    except Exception as e:
        print("\nTest failed: " + str(e))
        import traceback
        traceback.print_exc()
        sys.exit(1)