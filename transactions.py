"""Borrowing and return functions."""

from datetime import date, timedelta


LOAN_DAYS = 14
FEE_PER_DAY = 10


def issue_book(connection, book_id, member_id):
    book = connection.execute(
        "SELECT copies_available FROM books WHERE id = ?", (book_id,)
    ).fetchone()
    if book is None:
        raise ValueError("Book not found.")
    if book["copies_available"] < 1:
        raise ValueError("There are no copies of this book available.")

    member = connection.execute(
        "SELECT id FROM members WHERE id = ?", (member_id,)
    ).fetchone()
    if member is None:
        raise ValueError("Member not found.")

    today = date.today()
    due = today + timedelta(days=LOAN_DAYS)

    with connection:
        cursor = connection.execute(
            """
            INSERT INTO loans (book_id, member_id, issue_date, due_date)
            VALUES (?, ?, ?, ?)
            """,
            (book_id, member_id, today.isoformat(), due.isoformat()),
        )
        connection.execute(
            "UPDATE books SET copies_available = copies_available - 1 WHERE id = ?",
            (book_id,),
        )

    return {"id": cursor.lastrowid, "due_date": due.isoformat()}


def return_book(connection, loan_id):
    loan = connection.execute(
        """
        SELECT book_id, due_date, returned_date
        FROM loans WHERE id = ?
        """,
        (loan_id,),
    ).fetchone()

    if loan is None:
        raise ValueError("Loan not found.")
    if loan["returned_date"] is not None:
        raise ValueError("This book has already been returned.")

    returned = date.today()
    due = date.fromisoformat(loan["due_date"])
    late_days = max(0, (returned - due).days)
    fee = late_days * FEE_PER_DAY

    with connection:
        connection.execute(
            """
            UPDATE loans
            SET returned_date = ?, late_fee = ?
            WHERE id = ?
            """,
            (returned.isoformat(), fee, loan_id),
        )
        connection.execute(
            "UPDATE books SET copies_available = copies_available + 1 WHERE id = ?",
            (loan["book_id"],),
        )

    return fee


def get_current_loans(connection):
    return connection.execute(
        """
        SELECT loans.id, books.title, members.name,
               loans.issue_date, loans.due_date
        FROM loans
        JOIN books ON books.id = loans.book_id
        JOIN members ON members.id = loans.member_id
        WHERE loans.returned_date IS NULL
        ORDER BY loans.due_date
        """
    ).fetchall()


def get_overdue_loans(connection):
    return connection.execute(
        """
        SELECT loans.id, books.title, members.name,
               loans.issue_date, loans.due_date
        FROM loans
        JOIN books ON books.id = loans.book_id
        JOIN members ON members.id = loans.member_id
        WHERE loans.returned_date IS NULL AND loans.due_date < ?
        ORDER BY loans.due_date
        """,
        (date.today().isoformat(),),
    ).fetchall()


def get_member_loan_history(connection, member_id):
    member = connection.execute(
        "SELECT id FROM members WHERE id = ?", (member_id,)
    ).fetchone()
    if member is None:
        raise ValueError("Member not found.")

    return connection.execute(
        """
        SELECT loans.id, books.title, loans.issue_date, loans.due_date,
               loans.returned_date, loans.late_fee
        FROM loans
        JOIN books ON books.id = loans.book_id
        WHERE loans.member_id = ?
        ORDER BY loans.issue_date DESC
        """,
        (member_id,),
    ).fetchall()
