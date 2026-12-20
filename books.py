"""Functions for working with books."""

import sqlite3


def add_book(connection, title, author, isbn, year, copies_available):
    try:
        with connection:
            connection.execute(
                """
                INSERT INTO books (title, author, isbn, year, copies_available)
                VALUES (?, ?, ?, ?, ?)
                """,
                (title, author, isbn, year, copies_available),
            )
    except sqlite3.IntegrityError as error:
        if "books.isbn" in str(error):
            raise ValueError("That ISBN is already in the library.") from error
        raise


def get_all_books(connection):
    return connection.execute(
        "SELECT * FROM books ORDER BY title"
    ).fetchall()


def search_books(connection, search_term):
    term = "%" + search_term + "%"
    return connection.execute(
        """
        SELECT * FROM books
        WHERE title LIKE ? OR author LIKE ? OR isbn LIKE ?
        ORDER BY title
        """,
        (term, term, term),
    ).fetchall()


def update_book(connection, book_id, title, author, isbn, year, copies_available):
    try:
        with connection:
            result = connection.execute(
                """
                UPDATE books
                SET title = ?, author = ?, isbn = ?, year = ?, copies_available = ?
                WHERE id = ?
                """,
                (title, author, isbn, year, copies_available, book_id),
            )
    except sqlite3.IntegrityError as error:
        if "books.isbn" in str(error):
            raise ValueError("That ISBN is already in the library.") from error
        raise

    if result.rowcount == 0:
        raise ValueError("Book not found.")


def delete_book(connection, book_id):
    try:
        with connection:
            result = connection.execute(
                "DELETE FROM books WHERE id = ?", (book_id,)
            )
    except sqlite3.IntegrityError as error:
        raise ValueError("A book with loan records cannot be deleted.") from error

    if result.rowcount == 0:
        raise ValueError("Book not found.")
