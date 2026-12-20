"""Terminal menus for the library management system."""

import sqlite3
from datetime import date, datetime

import books
import members
import transactions
from database import get_connection, initialize_database


def ask_text(message):
    while True:
        value = input(message).strip()
        if value:
            return value
        print("Please enter a value.")


def ask_number(message, minimum=None, maximum=None):
    while True:
        try:
            value = int(input(message))
        except ValueError:
            print("Enter a whole number.")
            continue

        if minimum is not None and value < minimum:
            print("The number is too small.")
            continue
        if maximum is not None and value > maximum:
            print("The number is too large.")
            continue
        return value


def ask_email():
    while True:
        email = ask_text("Email: ")
        if "@" in email and "." in email.rsplit("@", 1)[-1]:
            return email
        print("Please enter a valid email address.")


def ask_date(message):
    while True:
        value = ask_text(message)
        try:
            return datetime.strptime(value, "%Y-%m-%d").date().isoformat()
        except ValueError:
            print("Use the date format YYYY-MM-DD.")


def show_table(headers, rows):
    rows = [[str(value) for value in row] for row in rows]
    widths = [
        max(len(header), *(len(row[index]) for row in rows))
        for index, header in enumerate(headers)
    ]

    print(" | ".join(header.ljust(widths[i]) for i, header in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))

    for row in rows:
        print(" | ".join(value.ljust(widths[i]) for i, value in enumerate(row)))

    if not rows:
        print("No records found.")


def show_books(rows):
    show_table(
        ["ID", "Title", "Author", "ISBN", "Year", "Available"],
        [
            (r["id"], r["title"], r["author"], r["isbn"], r["year"], r["copies_available"])
            for r in rows
        ],
    )


def show_members(rows):
    show_table(
        ["ID", "Name", "Email", "Phone", "Joined"],
        [(r["id"], r["name"], r["email"], r["phone"], r["join_date"]) for r in rows],
    )


def show_loans(rows):
    show_table(
        ["Loan", "Book", "Member", "Issued", "Due"],
        [(r["id"], r["title"], r["name"], r["issue_date"], r["due_date"]) for r in rows],
    )


def show_history(rows):
    show_table(
        ["Loan", "Book", "Issued", "Due", "Status", "Returned", "Fee"],
        [
            (
                r["id"],
                r["title"],
                r["issue_date"],
                r["due_date"],
                "Returned" if r["returned_date"] else "Borrowed",
                r["returned_date"] or "-",
                r["late_fee"],
            )
            for r in rows
        ],
    )


def book_details():
    title = ask_text("Book title: ")
    author = ask_text("Author: ")
    isbn = ask_text("ISBN: ")
    year = ask_number("Publication year: ", 1, date.today().year)
    copies = ask_number("Copies available: ", 0)
    return title, author, isbn, year, copies


def books_menu(connection):
    while True:
        print("\nBOOKS")
        print("1. Add a book")
        print("2. View all books")
        print("3. Search for a book")
        print("4. Edit a book")
        print("5. Delete a book")
        print("0. Back")

        choice = input("Select: ").strip()

        if choice == "1":
            books.add_book(connection, *book_details())
            print("Book added.")
        elif choice == "2":
            show_books(books.get_all_books(connection))
        elif choice == "3":
            show_books(books.search_books(connection, ask_text("Search: ")))
        elif choice == "4":
            book_id = ask_number("Book ID: ", 1)
            books.update_book(connection, book_id, *book_details())
            print("Book updated.")
        elif choice == "5":
            books.delete_book(connection, ask_number("Book ID: ", 1))
            print("Book deleted.")
        elif choice == "0":
            return
        else:
            print("Choose one of the options shown.")


def members_menu(connection):
    while True:
        print("\nMEMBERS")
        print("1. Add a member")
        print("2. View members")
        print("3. Edit a member")
        print("4. Delete a member")
        print("0. Back")

        choice = input("Select: ").strip()

        if choice == "1":
            members.add_member(
                connection,
                ask_text("Name: "),
                ask_email(),
                ask_text("Phone: "),
                date.today().isoformat(),
            )
            print("Member added.")
        elif choice == "2":
            show_members(members.get_all_members(connection))
        elif choice == "3":
            member_id = ask_number("Member ID: ", 1)
            name = ask_text("Name: ")
            email = ask_email()
            phone = ask_text("Phone: ")
            joined = ask_date("Join date (YYYY-MM-DD): ")
            members.update_member(connection, member_id, name, email, phone, joined)
            print("Member updated.")
        elif choice == "4":
            members.delete_member(connection, ask_number("Member ID: ", 1))
            print("Member deleted.")
        elif choice == "0":
            return
        else:
            print("Choose one of the options shown.")


def borrowing_menu(connection):
    while True:
        print("\nBORROWING")
        print("1. Issue a book")
        print("2. Return a book")
        print("3. Current loans")
        print("4. Overdue books")
        print("5. Member borrowing history")
        print("0. Back")

        choice = input("Select: ").strip()

        if choice == "1":
            book_id = ask_number("Book ID: ", 1)
            member_id = ask_number("Member ID: ", 1)
            loan = transactions.issue_book(connection, book_id, member_id)
            print("Book issued. Loan number: {}. Due: {}".format(loan["id"], loan["due_date"]))
        elif choice == "2":
            loan_id = ask_number("Loan ID: ", 1)
            fee = transactions.return_book(connection, loan_id)
            print("Book returned. Late fee: {}".format(fee))
        elif choice == "3":
            show_loans(transactions.get_current_loans(connection))
        elif choice == "4":
            show_loans(transactions.get_overdue_loans(connection))
        elif choice == "5":
            member_id = ask_number("Member ID: ", 1)
            show_history(transactions.get_member_loan_history(connection, member_id))
        elif choice == "0":
            return
        else:
            print("Choose one of the options shown.")


def main():
    connection = get_connection()
    try:
        initialize_database(connection)

        while True:
            print("\nLIBRARY MANAGEMENT SYSTEM")
            print("1. Books")
            print("2. Members")
            print("3. Borrowing")
            print("0. Exit")
            choice = input("Select: ").strip()

            try:
                if choice == "1":
                    books_menu(connection)
                elif choice == "2":
                    members_menu(connection)
                elif choice == "3":
                    borrowing_menu(connection)
                elif choice == "0":
                    print("Goodbye.")
                    break
                else:
                    print("Choose one of the options shown.")
            except ValueError as error:
                print("Error:", error)
            except sqlite3.Error as error:
                print("Database error:", error)
    finally:
        connection.close()


if __name__ == "__main__":
    main()
