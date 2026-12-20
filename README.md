# Library Management System

A small library system written in Python. It uses SQLite to keep track of books, members and borrowing records.

## What it can do

- Add, view, search, edit and delete books.
- Register members and update their details.
- Issue books and record returns.
- Show books that are still out or overdue.
- View a member's borrowing history.

## Requirements

- Python 3.8 or newer
- No extra Python packages are needed.

## Run the program

Open a terminal in the project folder and run:

```bash
python main.py
```

The database file, `library.db`, is created automatically the first time the program runs. A few sample books and members are added to an empty database.

Books are due 14 days after they are issued. A late fee of 10 per day is charged when a book is returned after its due date.

## Project files

- `main.py` – menus and terminal input.
- `books.py` – book records.
- `members.py` – member records.
- `transactions.py` – borrowing and returns.
- `database.py` – SQLite setup.
