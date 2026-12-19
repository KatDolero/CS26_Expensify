# Expensify: Expense Tracking System (Technical Documentation)

## 1. Project Information

| Item | Details |
|---|---|
| Project title | Expensify: Expense Tracking System |
| Student name(s) | Bryle Aranas, Katrina Dolero |
| Course / Section | CS 26 – Software Development Fundamentals / CS26L (3573) |
| Examination | Exam 3 (Weeks 6–7): Technical Documentation |
| **Language** | Python 3 |
| **GUI framework** | PyQt6 |
| **Database** | SQLite 3 (via the built-in `sqlite3` module) |
| **Currency** | Philippine Peso (₱) |
| **Entry point** | `main.py` |

---

## 2. System Overview and Objectives

### 2.1 Overview 

Expensify is an expense tracking system designed to help users manage their daily expenses, monitor monthly budgets, and organize spending by category. It provides a user-friendly graphical interface that allows users to efficiently record, update, and track their expenses.

The system is developed using Python, PyQt6, and SQLite, applying object-oriented programming principles, database management, and input validation.

### 2.2 Objectives

1. **Record and manage expenses.** Let a user add, edit, delete, search, and filter expenses with strict validation so that stored data is always clean.
2. **Support budgeting.** Let a user set a budget for the current month and give clear feedback (remaining amount, usage percentage, warning messages).
3. **Summarize spending visually.** Show totals, a category pie chart, a category report, and a read-only history of past months.
4. **Protect user data.** Keep each account's data separate and store passwords and recovery codes only as salted hashes.
5. **Apply course concepts.** Integrate OOP (classes and layers), SQLite (relational schema, transactions), and PyQt6 (event-driven GUI) in one working program.

### 2.3 Key features and implementation status

| Feature | Status |
|---|---|
| Account registration, login, password reset with recovery code | Implemented |
| Add / edit / delete expenses (current month only) | Implemented |
| Search by ID or description; filter by category | Implemented |
| Monthly budget (set/edit, remaining, usage %, warnings) | Implemented |
| Dashboard with cards, progress bar, pie chart, recent expenses | Implemented |
| Category report | Implemented |
| Read-only monthly history | Implemented |
| Per-account expense numbering | Implemented |
| Export to CSV/PDF | Planned, **not implemented** |
| Email-based password recovery | Planned, **not implemented** |
| User-defined categories | Planned, **not implemented** |
| Automated unit tests | Planned, **not implemented** |

### 2.4 Input–Process–Output

| Input | Process | Output |
|---|---|---|
| Name, email, password | Validate; hash with PBKDF2; insert into `users` | Account created; recovery code displayed |
| Description, category, amount, date | `Expense.from_input` validates; amount converted to cents; SQL `INSERT` | Row in table, status-bar message, refreshed totals |
| Monthly budget amount | Validate with `Decimal`; upsert into `budgets` | Updated budget, remaining amount, usage bar, warning text |
| Search text / category filter | Parameterized `SELECT … LIKE` | Filtered table |
| Month selection (history) | `SELECT` for that month; aggregate totals | Read-only summary and table |

### 2.5 Architecture

```mermaid
flowchart TD
    A[main.py] --> B[LoginDialog]
    A --> C[ExpensifyWindow]
    B --> D[Accounts]
    C --> E[ExpenseManager]
    E --> F[Expense - models.py]
    E --> G[ExpenseDatabase]
    D --> H[(expensify.db)]
    G --> H
```

---

## 3. Functional Requirements and Workflow

### 3.1 Functional requirements

| ID | Requirement | Status |
|---|---|---|
| FR-01 | The system shall register a user with name, valid email, and password of at least 8 characters. | Done |
| FR-02 | The system shall generate and show a one-time recovery code at registration. | Done |
| FR-03 | The system shall authenticate users by email and password. | Done |
| FR-04 | The system shall reset a password using email + recovery code and issue a new code. | Done |
| FR-05 | The system shall let a user add an expense with description, category, amount, and date. | Done |
| FR-06 | The system shall let a user edit and delete current-month expenses. | Done |
| FR-07 | The system shall let a user search by ID/description and filter by category. | Done |
| FR-08 | The system shall let a user set the current month's budget. | Done |
| FR-09 | The system shall display budget, total, remaining, transaction count, usage, and category chart. | Done |
| FR-10 | The system shall report totals per category. | Done |
| FR-11 | The system shall show past months as read-only. | Done |
| FR-12 | The system shall number expenses separately for each account. | Done |
| FR-13 | The system shall allow logout with confirmation. | Done |

### 3.2 Business rules

| Rule | Where enforced |
|---|---|
| Description must not be blank | `Expense.from_input`; SQL `CHECK` |
| Category ∈ {Food, Transport, School, Utilities, Other} | `Expense.from_input`; SQL `CHECK` |
| Amount: numeric, ≥ 0, ≤ 999,999,999,999.00, max two decimals | `Expense.from_input` |
| Date: real date, format `YYYY-MM-DD` | `Expense.from_input` |
| Date must be in the current month and not in the future | `ExpenseDatabase._current` |
| Only current-month expenses and budget can be changed | `update`, `delete`, `set_budget` |
| One account per email (case-insensitive) | `users.email` primary key + `.lower()` |

### 3.3 Workflow overview

```mermaid
flowchart TD
    S([Start]) --> L[Login dialog]
    L -->|Create account| R[Register and show recovery code] --> L
    L -->|Forgot password| P[Reset with recovery code] --> L
    L -->|Valid login| M[Main window]
    M --> AE[Add Expense]
    M --> VE[View Expenses]
    M --> RP[Reports]
    M --> HI[Monthly History]
    M -->|Log Out| L
    L -->|Close| X([Exit])
```

---

## 4. OOP Design

### 4.1 Classes, Attributes, and Methods

#### Class relationship diagram

```mermaid
classDiagram
    class Expense {
        +str expense_id
        +str description
        +str category
        +int amount_cents
        +str date
        +from_input()$ Expense
        +amount str
    }
    class Accounts {
        +path
        +hash_secret()$ str
        +verify()$ bool
        +register() str
        +login() bool
        +reset() str
    }
    class ExpenseDatabase {
        +path
        +email
        -_connect()
        -_initialize()
        +add()
        +update()
        +delete()
        +all()
        +totals()
        +get_budget()
        +set_budget()
        +history_months()
    }
    class ExpenseManager {
        -_database
        +save()
        +remove()
        +list_expenses()
        +summary()
        +monthly_summary()
        +set_budget()
    }
    class ExpensifyWindow
    class LoginDialog
    class CategoryPieChart
    QMainWindow <|-- ExpensifyWindow
    QDialog <|-- LoginDialog
    QWidget <|-- CategoryPieChart
    ExpensifyWindow --> ExpenseManager : uses
    ExpensifyWindow *-- CategoryPieChart : contains
    ExpenseManager --> ExpenseDatabase : uses
    ExpenseManager ..> Expense : creates
    ExpenseDatabase ..> Expense : returns
    LoginDialog --> Accounts : uses
```

#### Class responsibility table

| Class | Responsibility (why it exists) | Key attributes | Key methods |
|---|---|---|---|
| `Expense` | Represents one validated expense so the rest of the program passes around a single well-formed object instead of loose values. | `expense_id`, `description`, `category`, `amount_cents`, `date` | `from_input()` (factory + validation), `amount` (property) |
| `Accounts` | Handles credentials in one place so no other class touches password hashes. | `path` | `register`, `login`, `reset`, `hash_secret`, `verify` |
| `ExpenseDatabase` | The only class that runs SQL for expenses and budgets; owns the schema and transactions. | `path`, `email` | `add`, `update`, `delete`, `all`, `totals`, `get_budget`, `set_budget`, `history_months`, `_connect`, `_initialize` |
| `ExpenseManager` | Business-logic layer: builds validated `Expense` objects and validates budgets before the database is touched. | `_database` | `save`, `remove`, `list_expenses`, `summary`, `monthly_summary`, `set_budget` |
| `LoginDialog` | Login / sign-up / recovery screens. | `accounts`, `email`, `stack`, `signin`, `signup`, `recover` | `page`, `do_login`, `do_register`, `do_reset`, `show_code` |
| `ExpensifyWindow` | Main window with sidebar and five pages; connects widgets to the manager. | `manager`, `editing_id`, `month`, `stack`, `table`, `category_chart` | `build_*`, `navigate`, `refresh`, `save_expense`, `edit_expense`, `delete_expense`, `edit_budget` |
| `CategoryPieChart` | Custom-drawn pie chart and legend for category totals. | `values` | `set_values`, `paintEvent` |

### 4.2 Encapsulation, Inheritance, and Polymorphism

#### Objects and constructors

Objects are created when the program runs: one `Accounts` and `LoginDialog` per login screen, then one `ExpenseDatabase`, one `ExpenseManager`, and one `ExpensifyWindow` per signed-in session. Constructors set up state and enforce preconditions:

```python
class ExpenseDatabase:
    def __init__(self, path=None, email=None):
        if not email:
            raise ValueError('Sign in first.')
        self.path = str(path or Path(__file__).with_name('expensify.db'))
        self.email = email.strip().lower()
        self._initialize()
```

The constructor refuses to build a database object without a signed-in email, so no code can accidentally read or write another person's data. It also calls `_initialize()` so the tables always exist before use.

```python
class ExpenseManager:
    def __init__(self, database=None):
        self._database = database or ExpenseDatabase()
```

The manager receives its database through the constructor (dependency injection). `main.py` passes in an `ExpenseDatabase` already bound to the logged-in email.

#### Encapsulation

- **Hidden internal state.** `ExpenseManager._database` is marked private by convention. The GUI calls `manager.save(...)` and never writes SQL.
- **Hidden connection handling.** Callers of `ExpenseDatabase` never open, commit, or close connections:

```python
@contextmanager
def _connect(self):
    with closing(sqlite3.connect(self.path)) as con:
        con.execute('PRAGMA foreign_keys=ON')
        with con:
            yield con
```

- **Property for formatting.** Money is stored as integer cents, and `Expense.amount` hides the conversion:

```python
@property
def amount(self):
    return f'{self.amount_cents / 100:.2f}'
```

- **Hidden hashing details.** Salt, iteration count, and digest format live only in `Accounts.hash_secret` and `Accounts.verify`.

#### Inheritance

The program does not define its own inheritance hierarchy; it **inherits from PyQt6 base classes** so it can reuse window, dialog, and widget behavior:

```python
class ExpensifyWindow(QMainWindow): ...
class LoginDialog(QDialog): ...
class CategoryPieChart(QWidget): ...
```

`ExpensifyWindow` gets the status bar and central-widget system from `QMainWindow`; `LoginDialog` gets `exec()` and `accept()` from `QDialog`. **Not implemented:** a custom base class of our own (for example, a `Transaction` base with `Expense` and `Income` subclasses). That would be the next step if income tracking were added.

#### Polymorphism

- **Method overriding.** `CategoryPieChart` overrides `QWidget.paintEvent`; Qt calls it through the base-class interface whenever the widget must be redrawn:

```python
class CategoryPieChart(QWidget):
    def paintEvent(self, event):
        painter = QPainter(self)
        ...
```

- **Interchangeable callables.** In `fill_table`, edit and delete handlers are called through the same interface:

```python
for kind, color, action in [('edit', '#7045c4', self.edit_expense),
                            ('delete', '#b42335', self.delete_expense)]:
    ...
    btn.clicked.connect(lambda checked=False, record=e, fn=action: fn(record))
```

Likewise, the Log Out button is connected to `on_logout` if one is supplied, otherwise to `self.close`; both work because both are callables.

#### Collaboration in a real operation: saving an expense

| Step | Object | What it does |
|---|---|---|
| 1 | `ExpensifyWindow` | `save_expense()` reads the form widgets |
| 2 | `ExpenseManager` | `save()` calls `Expense.from_input(...)` |
| 3 | `Expense` | Validates description, category, amount, date; returns an `Expense` with `amount_cents` |
| 4 | `ExpenseManager` | Chooses `add()` or `update()` depending on `editing` |
| 5 | `ExpenseDatabase` | `_current()` checks the date rule, then runs the SQL inside a transaction |
| 6 | `ExpensifyWindow` | Shows a status message and calls `refresh()` / `navigate(2)` |

---

## 5. SQLite Database Design

The database file is `expensify.db`, created next to the source files. Tables are created with `CREATE TABLE IF NOT EXISTS`, so a missing file is created automatically.

### 5.1 Tables and Relationships

#### Schema (from `database.py`)

```sql
CREATE TABLE IF NOT EXISTS users (
    email TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    password TEXT NOT NULL,
    recovery TEXT NOT NULL,
    last_expense_no INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL REFERENCES users(email),
    description TEXT NOT NULL CHECK(length(trim(description)) > 0),
    category TEXT NOT NULL CHECK(category IN ('Food','Transport','School','Utilities','Other')),
    amount_cents INTEGER NOT NULL CHECK(amount_cents >= 0),
    date TEXT NOT NULL,
    display_id INTEGER
);

CREATE TABLE IF NOT EXISTS budgets (
    email TEXT NOT NULL REFERENCES users(email),
    month TEXT NOT NULL,
    amount_cents INTEGER NOT NULL CHECK(amount_cents >= 0),
    PRIMARY KEY (email, month)
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_expenses_email_display_id
    ON expenses(email, display_id);
```

`auth.py` also runs `CREATE TABLE IF NOT EXISTS users (email, name, password, recovery)` without `last_expense_no`; `ExpenseDatabase._initialize()` adds that column with `ALTER TABLE` if it is missing.

#### Column reference

| Table | Column | Type | Key / constraint | Purpose |
|---|---|---|---|---|
| `users` | `email` | TEXT | **PK** | Account identity (stored lowercase) |
| | `name` | TEXT | NOT NULL | Display name |
| | `password` | TEXT | NOT NULL | `salt:hash` of the password |
| | `recovery` | TEXT | NOT NULL | `salt:hash` of the recovery code |
| | `last_expense_no` | INTEGER | NOT NULL, default 0 | Counter for per-account expense numbers |
| `expenses` | `id` | INTEGER | **PK**, AUTOINCREMENT | Internal unique row ID |
| | `email` | TEXT | **FK → users.email**, NOT NULL | Owner of the expense |
| | `description` | TEXT | NOT NULL, CHECK non-blank | What was bought |
| | `category` | TEXT | NOT NULL, CHECK in list | Category |
| | `amount_cents` | INTEGER | NOT NULL, CHECK ≥ 0 | Amount in centavos |
| | `date` | TEXT | NOT NULL | `YYYY-MM-DD` |
| | `display_id` | INTEGER | Unique with `email` | Number shown to the user |
| `budgets` | `email` | TEXT | **PK part, FK → users.email** | Owner |
| | `month` | TEXT | **PK part** | `YYYY-MM` |
| | `amount_cents` | INTEGER | NOT NULL, CHECK ≥ 0 | Monthly budget |

#### Entity-relationship diagram

```mermaid
erDiagram
    USERS ||--o{ EXPENSES : records
    USERS ||--o{ BUDGETS : sets
    USERS {
        TEXT email PK
        TEXT name
        TEXT password
        TEXT recovery
        INTEGER last_expense_no
    }
    EXPENSES {
        INTEGER id PK
        TEXT email FK
        TEXT description
        TEXT category
        INTEGER amount_cents
        TEXT date
        INTEGER display_id
    }
    BUDGETS {
        TEXT email PK
        TEXT month PK
        INTEGER amount_cents
    }
```

**Relationships:** one user has many expenses and many budgets (at most one per month). Foreign keys are enforced because every connection runs `PRAGMA foreign_keys=ON`.

#### Why these design choices

- **Cents as integers** avoid floating-point rounding errors (for example, `0.1 + 0.2`).
- **`display_id` separate from `id`** lets every account see numbers starting at 1 while `id` stays globally unique.
- **`CHECK` constraints** repeat the key rules inside the database, so invalid data is rejected even if the Python validation were bypassed.

### 5.2 CRUD Operations and Transactions

#### CREATE

*Add expense* (`ExpenseDatabase.add`): the counter update and insert happen in one transaction.

```python
with self._connect() as con:
    con.execute('BEGIN IMMEDIATE')
    row = con.execute('SELECT last_expense_no FROM users WHERE email=?', (self.email,)).fetchone()
    next_display_id = row[0] + 1
    con.execute('UPDATE users SET last_expense_no=? WHERE email=?', (next_display_id, self.email))
    con.execute('INSERT INTO expenses(email,description,category,amount_cents,date,display_id) VALUES (?,?,?,?,?,?)',
                (self.email, expense.description, expense.category, expense.amount_cents, expense.date, next_display_id))
```

`BEGIN IMMEDIATE` takes the write lock before the counter is read, so two saves cannot get the same number.

*Register user* (`Accounts.register`):

```python
con.execute('INSERT INTO users(email,name,password,recovery) VALUES (?,?,?,?)',
            (email, name.strip(), self.hash_secret(password), self.hash_secret(code)))
```

*Set budget* (insert or update in one statement):

```python
con.execute('INSERT INTO budgets VALUES (?,?,?) ON CONFLICT(email,month) '
            'DO UPDATE SET amount_cents=excluded.amount_cents', (self.email, month, cents))
```

#### READ

```python
sql = ('SELECT CAST(display_id AS TEXT),description,category,amount_cents,date FROM expenses '
       'WHERE email=? AND substr(date,1,7)=? AND (CAST(display_id AS TEXT) LIKE ? OR description LIKE ?)')
params = [self.email, month, f'%{search}%', f'%{search}%']
if category != 'All':
    sql += ' AND category=?'; params.append(category)
... con.execute(sql + ' ORDER BY id ASC', params)
```

Other reads: `get_budget` (`SELECT amount_cents FROM budgets WHERE email=? AND month=?`), `history_months` (past months from `expenses` `UNION` `budgets`), and `totals`, which sums the rows returned by `all()`.

#### UPDATE

```python
cursor = con.execute(
    'UPDATE expenses SET description=?,category=?,amount_cents=?,date=? '
    'WHERE display_id=? AND email=? AND substr(date,1,7)=?',
    (expense.description, expense.category, expense.amount_cents, expense.date,
     expense.expense_id, self.email, date.today().strftime('%Y-%m')))
if not cursor.rowcount:
    raise ValueError('Expense not found or month is closed.')
```

Password reset also updates: `UPDATE users SET password=?, recovery=? WHERE email=?`.

#### DELETE

```python
cursor = con.execute(
    'DELETE FROM expenses WHERE display_id=? AND email=? AND substr(date,1,7)=?',
    (expense_id, self.email, date.today().strftime('%Y-%m')))
if not cursor.rowcount:
    raise ValueError('Expense not found or month is closed.')
```

#### Connection management, commit, and rollback

- **One connection per operation.** `_connect()` opens a connection, enables foreign keys, yields it, and always closes it (`closing(...)`).
- **Automatic commit/rollback.** Inside `with con:` a normal exit **commits**; an exception **rolls back**. For example, if the `INSERT` in `add()` failed after the counter `UPDATE`, the counter change would be undone too.
- **Parameterized queries.** Every user value is passed through `?` placeholders, which prevents SQL injection.
- **Ownership guard.** Every `UPDATE`/`DELETE` includes `email=?` so a user cannot change another user's rows.

#### Error handling

| Error | Raised by | How it is handled |
|---|---|---|
| Duplicate email | `sqlite3.IntegrityError` in `register` | Re-raised as `ValueError('An account already exists for this email.')` |
| No matching row for update/delete | `cursor.rowcount == 0` | `ValueError('Expense not found or month is closed.')` |
| Legacy database without `email` column | `_initialize` | `ValueError` shown as "Startup Error" in `main.py` |
| Any other database failure | `sqlite3.Error` | Caught in the GUI and shown in a `QMessageBox` |

---

## 6. PyQt GUI Design and Integration

### 6.1 Screens and purpose

| # | Screen | Purpose | Main controls |
|---|---|---|---|
| 1 | Login: Sign In | Authenticate | `QLineEdit` ×2 (email, password hidden), `QPushButton` |
| 2 | Login: Create Account | Register | `QLineEdit` ×4, `QPushButton` |
| 3 | Login: Forgot Password | Reset password | `QLineEdit` ×4, `QPushButton` |
| 4 | Dashboard | Monthly overview | Cards (`QFrame`+`QLabel`), `QProgressBar`, `CategoryPieChart`, `QTableWidget`, edit-budget button |
| 5 | Add Expense | Create/edit an expense | `QLineEdit` (description, amount), `QComboBox` (category), `QDateEdit` (calendar popup), Save / Clear buttons |
| 6 | View Expenses | Browse, search, edit, delete | `QLineEdit` (search), `QComboBox` (filter), `QTableWidget`, Add / Edit / Delete buttons |
| 7 | Reports | Category totals | `QTableWidget`, total `QLabel` |
| 8 | Monthly History | Read-only past months | `QComboBox` (month), summary `QLabel`, `QTableWidget` |

**Layout.** `LoginDialog` places a branded panel and a `QStackedWidget` of forms side by side in a `QHBoxLayout`. `ExpensifyWindow` places a fixed-width sidebar and a `QStackedWidget` of five pages (each inside a `QScrollArea`) in a `QHBoxLayout`. Forms use `QGridLayout`; pages use `QVBoxLayout`.

### 6.2 Signals and slots

| Widget | Signal | Slot (handler) |
|---|---|---|
| Sign In / Create Account / Reset buttons | `clicked` | `do_login`, `do_register`, `do_reset` |
| Link buttons (e.g., "Forgot password?") | `clicked` | `stack.setCurrentIndex(i)` |
| Sidebar navigation buttons | `clicked` | `navigate(i)` or `new_expense()` for Add Expense |
| Log Out button | `clicked` | `logout` (from `main.py`) |
| Save Expense button | `clicked` | `save_expense` |
| Clear / Cancel button | `clicked` | `new_expense` |
| Search box | `textChanged` | `refresh_expenses` |
| Category filter | `currentTextChanged` | `refresh_expenses` |
| Edit / Delete buttons (table) | `clicked` | `edit_selected` / `delete_selected` |
| Row icon buttons | `clicked` | `edit_expense(record)` / `delete_expense(record)` |
| Edit budget (pencil) | `clicked` | `edit_budget` |
| History month selector | `currentTextChanged` | `show_history` |
| `QTimer` (1 second) | `timeout` | `check_month` (refreshes if the month changed) |

### 6.3 Input validation and user feedback

| Where | Validation | Feedback to user |
|---|---|---|
| Registration | Name and email format, password ≥ 8, confirmation match | `QMessageBox.warning` |
| Login | Hash comparison | "Incorrect email or password." |
| Add/Edit Expense | `Expense.from_input` (description, category, amount, date), then date-in-current-month rule | `QMessageBox.warning` titled *Cannot Save Expense* |
| Delete | Confirmation dialog | *Confirm Delete* (Yes/No) |
| Budget | Non-negative, ≤ 2 decimals | *Invalid Budget* message box |
| No selection | Row must be selected | *Select an Expense* message box |
| Success | — | Status-bar message for four seconds |

### 6.4 Flow: user action → event handler → logic → SQLite → feedback

```mermaid
sequenceDiagram
    participant U as User
    participant W as ExpensifyWindow
    participant M as ExpenseManager
    participant X as Expense
    participant D as ExpenseDatabase
    participant S as SQLite
    U->>W: Click "Save Expense"
    W->>M: save(id, description, category, amount, date)
    M->>X: Expense.from_input(...)
    X-->>M: validated Expense (or ValueError)
    M->>D: add(expense)
    D->>S: BEGIN IMMEDIATE / UPDATE users / INSERT expenses
    S-->>D: commit
    D-->>W: success
    W-->>U: Status message and refreshed tables, chart, totals
```

If any step raises `ValueError` or `sqlite3.Error`, the `except` block in `save_expense` shows a warning dialog and nothing is saved.

### 6.5 Screenshots

Screenshots were taken from the running application on Windows. The same images are compiled in the PDF submission.

![Figure 1 – Sign In screen][Screenshot/Sign in screen.png]

![Figure 2 – Create Account screen][Screenshot/Create account screen.png]

![Figure 3 – Dashboard][Screenshot/Dashboard.png]

![Figure 4 – Add Expense form][Screenshot/Add expense form.png]

![Figure 5 – View Expenses with search/filter][Screenshot/View Expenses .png]

![Figure 6 – Reports][Screenshot/Reports.png]

![Figure 7 – Monthly History][Screenshot/Monthly History.png]

![Figure 8 – Validation error message][Screenshot/Validation error message.png]

---

## 7. Implemented Functions

### 7.1 Major functions

| Function | Implemented in | Collaborating classes |
|---|---|---|
| Register / log in / reset password | `LoginDialog.do_*` → `Accounts` | `LoginDialog`, `Accounts`, SQLite `users` |
| Add / edit expense | `ExpensifyWindow.save_expense` → `ExpenseManager.save` → `ExpenseDatabase.add/update` | Window, Manager, `Expense`, Database |
| Delete expense | `delete_expense` → `ExpenseManager.remove` → `ExpenseDatabase.delete` | Window, Manager, Database |
| Search / filter | `refresh_expenses` → `list_expenses` → `ExpenseDatabase.all` | Window, Manager, Database |
| Set budget | `edit_budget` → `ExpenseManager.set_budget` → `ExpenseDatabase.set_budget` | Window, Manager, Database |
| Dashboard summary | `ExpensifyWindow.refresh` | Window, Manager, `CategoryPieChart` |
| Category report | `refresh` fills `report_table` | Window, Manager |
| Monthly history | `refresh_history`, `show_history` | Window, Manager |
| Logout | `logout` in `main.py` | `main`, `ExpensifyWindow` |

### 7.2 Complete transaction workflow: adding an expense

1. The user clicks **Add Expense** in the sidebar; `new_expense()` clears the form and shows page 1.
2. The user types `Lunch`, picks **Food**, enters `150.00`, and keeps today's date.
3. The user clicks **Save Expense**, which emits `clicked` and runs `save_expense()`.
4. `save_expense()` calls `manager.save('', 'Lunch', 'Food', '150.00', '2026-MM-DD', editing=False)`.
5. `ExpenseManager.save()` calls `Expense.from_input(...)`, which checks the description, category, amount (`Decimal`, two decimals, range), and date format, and converts the amount to `15000` cents.
6. Because `editing` is `False`, the manager calls `ExpenseDatabase.add(expense)`.
7. `add()` calls `_current()` to confirm the date is in the current month and not in the future.
8. `add()` opens a connection, runs `BEGIN IMMEDIATE`, reads `last_expense_no`, increments it, and inserts the expense with that number as `display_id`.
9. Leaving the `with` block **commits** the transaction and closes the connection.
10. Control returns to `save_expense()`, which shows "Expense saved successfully." in the status bar, then calls `navigate(2)`.
11. `navigate()` calls `refresh()`, which re-queries the database and updates the table, dashboard cards, progress bar, pie chart, and report.

### 7.3 How errors are presented

Validation and database errors are raised as `ValueError` or `sqlite3.Error` in the lower layers. The GUI catches them and shows a `QMessageBox.warning` with a plain-language message (for example, "Amount must be nonnegative with at most two decimal places."). No traceback is shown to the user, and the form keeps its values so the user can correct the input. Unexpected startup errors are shown by `main.py` in a *Startup Error* dialog.

---

## 8. Testing, Debugging, and Results

### 8.1 Test cases

| ID | Feature | Input / precondition | Expected | Actual (observed) | Status | Evidence |
|---|---|---|---|---|---|---|
| T1 | Add expense (valid) | `E001, Lunch, Food, 150.00, 2026-11-30` | Row saved; amount shown as `150.00` | Saved; listing returned `E001` with `150.00` | Pass | script output T1/T1b |
| T2 | Duplicate ID | Add `E001` again | Rejected | `sqlite3.IntegrityError: UNIQUE constraint failed: expenses.id`; GUI converts it to "This expense ID already exists." | Pass | T2 output |
| T3 | Non-numeric amount | amount `abc` | Rejected | `ValueError: Amount must be a number.` | Pass | T3 output |
| T4 | Negative amount | `-5` | Rejected | `ValueError: Amount must be nonnegative with at most two decimal places.` | Pass | T3b output |
| T5 | Too many decimals | `12.345` | Rejected | Same `ValueError` as T4 | Pass | T3c output |
| T6 | Boundary: zero amount | `0` | Accepted (rule is ≥ 0) | Saved as `0.00` | Pass | T3d output |
| T7 | `NaN` amount | `NaN` | Rejected | `ValueError` (non-finite check) | Pass | T3e output |
| T8 | Blank description | `"   "` | Rejected | `ValueError: Expense ID and description are required.` | Pass | T4 output |
| T9 | Invalid category | `Games` | Rejected | `ValueError: Choose a valid category.` | Pass | T4b output |
| T10 | Impossible date | `2026-02-30` | Rejected | `ValueError: Date must be valid and use YYYY-MM-DD.` | Pass | T5 output |
| T11 | Unpadded date | `2026-2-3` | Rejected | `ValueError: Date must use YYYY-MM-DD.` | Pass | T5b output |
| T12 | Update expense | Edit `E001` to `Lunch (edited)`, `175.50` | Row updated | Saved; amount `175.50` | Pass | T6 output |
| T13 | Update / delete missing ID | `E999` update, delete `E003` twice | "not found" error | `ValueError: Expense ID not found.` each time | Pass | T6b, T7b output |
| T14 | Search and SQL-injection text | search `edited`; search `' OR 1=1 --` | First finds `E001`; second returns no rows and no error | `['E001']`; second returned 0 rows | Pass | T8, T11 output |
| T15 | Budget validation | `5000.00`, `-1`, `abc` | First stored; others rejected | Stored as `500000` centavos; `-1` → `Enter a nonnegative budget…`; `abc` → `Enter a valid budget amount.` | Pass | T9 outputs |
| T16 | Monthly summary | One Food expense `175.50` in `2026-11` | Total 17550 centavos, 1 record | `(17550, 1, {'Food': 17550})` | Pass | T10 output |
| T17 | Registration and login | Register `ana@example.com`; log in with different case and trailing space; wrong password | Login succeeds, wrong password fails; duplicates rejected | `True`, `False`; duplicate → "An account already exists for this email." Stored password begins with a salt, not plain text | Pass | A1–A6 output |
| T18 | **Very large amount** (GUI) | Add Expense with amount `99999999999999999999.00` | Friendly validation message | Before fix: the application window closed and the terminal showed `OverflowError: Python int too large to convert to SQLite INTEGER`. After fix: warning box "Amount is too large (maximum is 999,999,999,999.00)." and the application stayed open | **Fail → fixed, retest Pass** | Figures 8 and 9; see 8.3 |

### 8.2 Debugging investigation: huge amounts

**Symptom.** While testing boundaries, an amount of `99999999999999999999.00` produced `OverflowError: Python int too large to convert to SQLite INTEGER`, not a validation message.

**What was checked.**

1. `Expense.from_input()` accepted the value: it only checked finite, non-negative, and two decimals. There was no upper limit.
2. The amount becomes `int(money * 100)`, about 10²² centavos. SQLite stores integers in at most 64 bits (about 9.2 × 10¹⁸), so the `INSERT` in `ExpenseDatabase.add()` failed. A value like `90000000000000000.00` still fit and was accepted before the fix (script check 12b).
3. `ExpensifyWindow.save_expense()` only catches `ValueError`, `sqlite3.IntegrityError`, and `sqlite3.Error`. `OverflowError` is none of these, so the exception escapes the slot. In PyQt6 an exception that escapes a slot normally ends the program, so the user would see the app close instead of a message. When the amount was entered in the running application, the window closed and the terminal printed the `OverflowError` (Figure 8).
4. For comparison, the budget path already had an upper bound (`999999999999`) in `ExpenseManager.set_budget()`, so only the expense path was unprotected.

**Cause.** Missing upper-bound validation for expense amounts, so a value valid in Python was invalid for the SQLite column.

**Fix.** Add a maximum amount that matches the budget limit, in `models.py`:

```python
MAX_AMOUNT = Decimal('999999999999')
...
if money > MAX_AMOUNT:
    raise ValueError('Amount is too large (maximum is 999,999,999,999.00).')
```

**Retest.** After applying the change to `models.py`, the same amount was entered in the running application:

| Input | Where tested | Result |
|---|---|---|
| `99999999999999999999.00` | Running application | Warning box "Amount is too large (maximum is 999,999,999,999.00)." and the window stayed open (Figure 9) |
| `1000000000000.00` | Script, patched copy | same `ValueError` |
| `999999999999.00` | Script, patched copy | saved |
| `150.00` | Script, patched copy | saved |

### 8.3 Verification notes

- All SQL values are passed as `?` parameters, and T14 shows injection-style input behaves as plain text.
- Money is stored as integers, so `0.1 + 0.2`-style rounding errors cannot appear in totals.
- Account rows were checked after registration: `password` and `recovery` contain `salt:hash`, not the original text.

---

## 9. Conclusion and Limitations

### 9.1 Conclusion

Expensify meets its goals: it provides secure multi-account access, complete expense CRUD with strict validation, monthly budgeting with visual feedback, category reporting, and read-only history. The project demonstrates a clean layered architecture (GUI → manager → repository → SQLite), sound OOP practice (encapsulation, framework inheritance, polymorphic callbacks), and careful relational design (foreign keys, check constraints, transactions, per-user numbering).

### 9.2 Limitations and possible improvements

| Area | Current limitation | Possible improvement |
|---|---|---|
| Account recovery | Only a one-time recovery code; no email-based reset. If the code is lost, the password cannot be recovered | Email or security-question recovery |
| Login security | No lockout or rate-limiting after repeated failed logins | Attempt counter with temporary lockout |
| Past records | Expenses can only be added for the current month and cannot be corrected after the month ends | Optional "reopen month" or admin correction |
| Budgets | One budget per month, entered manually; no per-category budgets or carry-over | Category budgets and recurring budgets |
| Search | `LIKE` wildcards (`%`, `_`) typed by the user are not escaped, so they act as wildcards | Escape wildcard characters |
| Recent expenses | The Dashboard's "Recent Expenses" uses `list_expenses()[:6]` on an oldest-first query, so it shows the *first* six of the month rather than the latest six | Sort by newest first for this table |
| Reports | Only a category table; no date-range selection, charts across months, or export | CSV/PDF export, multi-month trends |
| Categories | Fixed list of five categories | User-defined categories |
| Currency | Hard-coded to Philippine Peso | Configurable currency |
| Storage | Single local SQLite file; no sync or backup | Backup/restore and optional cloud sync |
| Code structure | `expense_manager.py` contains the same class definition twice (harmless, but redundant); the `users` table is defined in both `auth.py` and `database.py` | Remove the duplicate block and centralize schema creation |
| Automated testing | Testing is manual | Add `unittest`/`pytest` tests for `Expense.from_input`, `ExpenseDatabase`, and `Accounts` |

---

## 10. References

- Python Software Foundation. *sqlite3 — DB-API 2.0 interface for SQLite databases.* https://docs.python.org/3/library/sqlite3.html
- Python Software Foundation. *hashlib — Secure hashes and message digests* (`pbkdf2_hmac`). https://docs.python.org/3/library/hashlib.html
- Python Software Foundation. *hmac — Keyed-hashing for message authentication* (`compare_digest`). https://docs.python.org/3/library/hmac.html
- Python Software Foundation. *secrets — Generate secure random numbers.* https://docs.python.org/3/library/secrets.html
- Python Software Foundation. *decimal — Decimal fixed-point and floating-point arithmetic.* https://docs.python.org/3/library/decimal.html
-  Python Software Foundation. *dataclasses — Data Classes.* https://docs.python.org/3/library/dataclasses.html
- Riverbank Computing. *PyQt6 Reference Guide.* https://www.riverbankcomputing.com/static/Docs/PyQt6/
- The Qt Company. *Qt for Python documentation.* https://doc.qt.io/qtforpython-6/
- SQLite Consortium. *SQLite Documentation* (foreign keys, transactions, `BEGIN IMMEDIATE`). https://www.sqlite.org/docs.html
- OWASP. *Password Storage Cheat Sheet.* https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
