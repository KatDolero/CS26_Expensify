import sqlite3
from pathlib import Path
from contextlib import contextmanager, closing
from datetime import date
from models import Expense

class ExpenseDatabase:
    def __init__(self, path=None, email=None):
        if not email:
            raise ValueError('Sign in first.')
        self.path = str(path or Path(__file__).with_name('expensify.db'))
        self.email = email.strip().lower()
        self._initialize()

    @contextmanager
    def _connect(self):
        with closing(sqlite3.connect(self.path)) as con:
            con.execute('PRAGMA foreign_keys=ON')
            with con:
                yield con

    def _initialize(self):
        with self._connect() as con:
            con.execute('CREATE TABLE IF NOT EXISTS users (email TEXT PRIMARY KEY, name TEXT NOT NULL, password TEXT NOT NULL, recovery TEXT NOT NULL)')
            con.execute("""CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL REFERENCES users(email),
                description TEXT NOT NULL CHECK(length(trim(description)) > 0),
                category TEXT NOT NULL CHECK(category IN ('Food','Transport','School','Utilities','Other')),
                amount_cents INTEGER NOT NULL CHECK(amount_cents >= 0), date TEXT NOT NULL)""")
            con.execute('CREATE TABLE IF NOT EXISTS budgets (email TEXT NOT NULL REFERENCES users(email), month TEXT NOT NULL, amount_cents INTEGER NOT NULL CHECK(amount_cents >= 0), PRIMARY KEY(email, month))')
            if 'email' not in [r[1] for r in con.execute('PRAGMA table_info(expenses)')]:
                raise ValueError('Legacy database detected. Back it up and use a new database.')
            if not con.execute('SELECT 1 FROM users WHERE email=?', (self.email,)).fetchone():
                raise ValueError('Unknown account.')

    def get_budget(self, month):
        with self._connect() as con:
            row = con.execute('SELECT amount_cents FROM budgets WHERE email=? AND month=?', (self.email, month)).fetchone()
        return row[0] if row else None

    def set_budget(self, month, cents):
        if month != date.today().strftime('%Y-%m'):
            raise ValueError('Only the current month can be changed.')
        with self._connect() as con:
            con.execute('INSERT INTO budgets VALUES (?,?,?) ON CONFLICT(email,month) DO UPDATE SET amount_cents=excluded.amount_cents', (self.email, month, cents))

    def _current(self, expense):
        if expense.date[:7] != date.today().strftime('%Y-%m') or expense.date > date.today().isoformat():
            raise ValueError('Choose a date in the current month, not in the future.')

    def add(self, expense):
        self._current(expense)
        with self._connect() as con:
            cursor = con.execute('INSERT INTO expenses(email,description,category,amount_cents,date) VALUES (?,?,?,?,?)', (self.email, expense.description, expense.category, expense.amount_cents, expense.date))
            expense.expense_id = str(cursor.lastrowid)

    def update(self, expense):
        self._current(expense)
        with self._connect() as con:
            cursor = con.execute('UPDATE expenses SET description=?,category=?,amount_cents=?,date=? WHERE id=? AND email=? AND substr(date,1,7)=?', (expense.description,expense.category,expense.amount_cents,expense.date,expense.expense_id,self.email,date.today().strftime('%Y-%m')))
            if not cursor.rowcount: raise ValueError('Expense not found or month is closed.')

    def delete(self, expense_id):
        with self._connect() as con:
            cursor = con.execute('DELETE FROM expenses WHERE id=? AND email=? AND substr(date,1,7)=?', (expense_id,self.email,date.today().strftime('%Y-%m')))
            if not cursor.rowcount: raise ValueError('Expense not found or month is closed.')

    def all(self, search='', category='All', month=None):
        month = month or date.today().strftime('%Y-%m')
        sql = 'SELECT CAST(id AS TEXT),description,category,amount_cents,date FROM expenses WHERE email=? AND substr(date,1,7)=? AND (CAST(id AS TEXT) LIKE ? OR description LIKE ?)'
        params = [self.email,month,f'%{search}%',f'%{search}%']
        if category != 'All':
            sql += ' AND category=?'; params.append(category)
        with self._connect() as con:
            return [Expense(*r) for r in con.execute(sql+' ORDER BY id ASC',params)]

    def history_months(self):
        with self._connect() as con:
            return [r[0] for r in con.execute('SELECT substr(date,1,7) AS month FROM expenses WHERE email=? AND substr(date,1,7)<? UNION SELECT month FROM budgets WHERE email=? AND month<? ORDER BY month DESC', (self.email,date.today().strftime('%Y-%m'),self.email,date.today().strftime('%Y-%m')))]

    def totals(self, month=None):
        records = self.all(month=month)
        categories = {}
        for e in records: categories[e.category] = categories.get(e.category,0)+e.amount_cents
        return sum(categories.values()),len(records),categories
