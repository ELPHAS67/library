"""Functions for managing library members."""

import sqlite3


def add_member(connection, name, email, phone, join_date):
    try:
        with connection:
            connection.execute(
                """
                INSERT INTO members (name, email, phone, join_date)
                VALUES (?, ?, ?, ?)
                """,
                (name, email, phone, join_date),
            )
    except sqlite3.IntegrityError as error:
        if "members.email" in str(error):
            raise ValueError("That email is already registered.") from error
        raise


def get_all_members(connection):
    return connection.execute(
        "SELECT * FROM members ORDER BY name"
    ).fetchall()


def update_member(connection, member_id, name, email, phone, join_date):
    try:
        with connection:
            result = connection.execute(
                """
                UPDATE members
                SET name = ?, email = ?, phone = ?, join_date = ?
                WHERE id = ?
                """,
                (name, email, phone, join_date, member_id),
            )
    except sqlite3.IntegrityError as error:
        if "members.email" in str(error):
            raise ValueError("That email is already registered.") from error
        raise

    if result.rowcount == 0:
        raise ValueError("Member not found.")


def delete_member(connection, member_id):
    try:
        with connection:
            result = connection.execute(
                "DELETE FROM members WHERE id = ?", (member_id,)
            )
    except sqlite3.IntegrityError as error:
        raise ValueError("A member with loan records cannot be deleted.") from error

    if result.rowcount == 0:
        raise ValueError("Member not found.")
