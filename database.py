"""Database setup for the library system."""

import sqlite3
from pathlib import Path


DB_FILE = Path(__file__).with_name("library.db")


def get_connection():
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(connection):
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            isbn TEXT NOT NULL UNIQUE,
            year INTEGER NOT NULL,
            copies_available INTEGER NOT NULL CHECK (copies_available >= 0)
        );

        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT NOT NULL,
            join_date TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL REFERENCES books(id) ON DELETE RESTRICT,
            member_id INTEGER NOT NULL REFERENCES members(id) ON DELETE RESTRICT,
            issue_date TEXT NOT NULL,
            due_date TEXT NOT NULL,
            returned_date TEXT,
            late_fee INTEGER NOT NULL DEFAULT 0 CHECK (late_fee >= 0)
        );

        CREATE TABLE IF NOT EXISTS app_metadata (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        """
    )

    already_seeded = connection.execute(
        "SELECT value FROM app_metadata WHERE key = ?",
        ("sample_data_initialized",),
    ).fetchone()

    if already_seeded is None:
        if connection.execute("SELECT COUNT(*) FROM books").fetchone()[0] == 0:
            connection.executemany(
                """
                INSERT INTO books (title, author, isbn, year, copies_available)
                VALUES (?, ?, ?, ?, ?)
                """,
                [
                    ("The Hobbit", "J.R.R. Tolkien", "9780547928227", 1937, 3),
                    ("Pride and Prejudice", "Jane Austen", "9780141439518", 1813, 2),
                    ("1984", "George Orwell", "9780451524935", 1949, 4),
                ],
            )

        if connection.execute("SELECT COUNT(*) FROM members").fetchone()[0] == 0:
            connection.executemany(
                """
                INSERT INTO members (name, email, phone, join_date)
                VALUES (?, ?, ?, ?)
                """,
                [
                    ("Alex Morgan", "alex@example.com", "555-0101", "2025-01-15"),
                    ("Jamie Lee", "jamie@example.com", "555-0102", "2025-02-20"),
                ],
            )

        connection.execute(
            "INSERT INTO app_metadata (key, value) VALUES (?, ?)",
            ("sample_data_initialized", "yes"),
        )

    connection.commit()
