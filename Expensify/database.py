import sqlite3
from pathlib import Path
from models import Expense

class ExpenseDatabase:
    def __init__(self, path=None):
        self.path = str(path or Path(__file__).with_name('expensify.db'))
        self._initialize()

    def _connect(self):
        return sqlite3.connect(self.path)

    def _initialize(self):
        with self._connect() as con:
            con.execute('''CREATE TABLE IF NOT EXISTS expenses (
                id TEXT PRIMARY KEY NOT NULL,
                description TEXT NOT NULL CHECK(length(trim(description)) > 0),
                category TEXT NOT NULL CHECK(category IN ('Food','Transport','School','Utilities','Other')),
                amount_cents INTEGER NOT NULL CHECK(amount_cents >= 0),
                date TEXT NOT NULL
            )''')

            con.execute('CREATE TABLE IF NOT EXISTS budgets (month TEXT PRIMARY KEY, amount_cents INTEGER NOT NULL CHECK(amount_cents >= 0))')

    def get_budget(self, month):
        with self._connect() as con:
            row = con.execute('SELECT amount_cents FROM budgets WHERE month=?', (month,)).fetchone()
        return row[0] if row else None

    def set_budget(self, month, cents):
        with self._connect() as con:
            con.execute('INSERT INTO budgets VALUES (?, ?) ON CONFLICT(month) DO UPDATE SET amount_cents=excluded.amount_cents', (month, cents))

    def add(self, expense: Expense):
        with self._connect() as con:
            con.execute('INSERT INTO expenses VALUES (?, ?, ?, ?, ?)',
                        (expense.expense_id, expense.description, expense.category, expense.amount_cents, expense.date))

    def update(self, expense: Expense):
        with self._connect() as con:
            cursor = con.execute('''UPDATE expenses SET description=?, category=?, amount_cents=?, date=? WHERE id=?''',
                                 (expense.description, expense.category, expense.amount_cents, expense.date, expense.expense_id))
            if cursor.rowcount == 0:
                raise ValueError('Expense ID not found.')

    def delete(self, expense_id):
        with self._connect() as con:
            cursor = con.execute('DELETE FROM expenses WHERE id=?', (expense_id,))
            if cursor.rowcount == 0:
                raise ValueError('Expense ID not found.')

    def all(self, search='', category='All'):
        sql = 'SELECT id, description, category, amount_cents, date FROM expenses WHERE (id LIKE ? OR description LIKE ?)'
        term = f'%{search}%'
        params = [term, term]
        if category != 'All':
            sql += ' AND category=?'
            params.append(category)
        sql += ' ORDER BY date DESC, id ASC'
        with self._connect() as con:
            rows = con.execute(sql, params).fetchall()
        return [Expense(*row) for row in rows]

    def totals(self):
        with self._connect() as con:
            total, count = con.execute('SELECT COALESCE(SUM(amount_cents),0), COUNT(*) FROM expenses').fetchone()
            categories = dict(con.execute('SELECT category, SUM(amount_cents) FROM expenses GROUP BY category').fetchall())
        return total, count, categories
