# Expensify: Expense Tracking System

### Every peso has a purpose.

## Project Overview

Expensify is an expense tracking system designed to help users manage their daily expenses, monitor monthly budgets, and organize spending by category. It provides a user-friendly graphical interface that allows users to efficiently record, update, and track their expenses.

The system is developed using Python, PyQt6, and SQLite,
applying object-oriented programming principles, database
management, and input validation.

## System Features

### Account Management
- User registration and login
- Secure password hashing
- Password recovery using a recovery code
- Separate database for each user
- Logout with confirmation

### Dashboard
- Editable monthly budget
- Total monthly expenses
- Remaining budget
- Total transactions
- Monthly budget usage progress bar
- Budget limit notifications
- Expense category pie chart
- Recent expenses with edit and delete actions

### Expense Management
- Add new expense records
- View existing expenses
- Edit and delete expenses
- Search by expense ID or description
- Filter expenses by category
- Input validation

### Reports
- Expense summary by category
- Overall expense total

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Programming language |
| PyQt6 | Graphical user interface |
| SQLite | Database management |
| OOP | System architecture |
| VS Code | Development environment |
| Git and GitHub | Version control and repository hosting |

## Project Structure

    CS26_Expensify/
    ├── .gitignore
    ├── README.md
    └── Expensify/
        ├── main.py
        ├── auth.py
        ├── login.py
        ├── gui.py
        ├── database.py
        ├── expense_manager.py
        ├── models.py
        └── requirements.txt

## Database Management

Expensify uses SQLite to store user accounts, expense records,
and monthly budgets. The required database files and tables
are automatically created when the application runs.

Personal database files are excluded from the GitHub
repository through the .gitignore file.

## Object-Oriented Programming

The system applies encapsulation, inheritance, polymorphism,
classes, and objects. The graphical user interface, business
logic, data validation, and database operations are organized
into separate modules for maintainability.

## System Limitations

- Supports Philippine pesos (PHP).
- Uses five predefined expense categories.
- Dashboard displays the current month's expenses.

## Future Enhancements

- Custom expense categories
- Monthly and yearly report selection
- Recurring expense management


---

**Expensify — Every peso has a purpose.**
