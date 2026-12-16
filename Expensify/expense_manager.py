from models import Expense
from database import ExpenseDatabase

class ExpenseManager:
    """Business logic layer between the GUI and SQLite repository."""
    def __init__(self, database=None):
        self._database = database or ExpenseDatabase()

    def save(self, expense_id, description, category, amount, date, editing=False):
        expense = Expense.from_input(expense_id, description, category, amount, date)
        if editing:
            self._database.update(expense)
        else:
            self._database.add(expense)
        return expense

    def remove(self, expense_id):
        self._database.delete(expense_id)

    def list_expenses(self, search='', category='All', month=None):
        return self._database.all(search, category, month)

    def history_months(self):
        return self._database.history_months()

    def summary(self):
        return self._database.totals()

    def get_budget(self, month):
        return self._database.get_budget(month)

    def set_budget(self, month, amount):
        from decimal import Decimal, InvalidOperation
        try:
            value = Decimal(str(amount))
            if not value.is_finite() or not 0 <= value <= Decimal('999999999999') or value != value.quantize(Decimal('0.01')):
                raise ValueError('Enter a nonnegative budget with at most two decimal places.')
        except InvalidOperation:
            raise ValueError('Enter a valid budget amount.') from None
        self._database.set_budget(month, int(value * 100))

    def monthly_summary(self, month):
        return self._database.totals(month)
from models import Expense
from database import ExpenseDatabase

class ExpenseManager:
    """Business logic layer between the GUI and SQLite repository."""
    def __init__(self, database=None):
        self._database = database or ExpenseDatabase()

    def save(self, expense_id, description, category, amount, date, editing=False):
        expense = Expense.from_input(expense_id, description, category, amount, date)
        if editing:
            self._database.update(expense)
        else:
            self._database.add(expense)
        return expense

    def remove(self, expense_id):
        self._database.delete(expense_id)

    def list_expenses(self, search='', category='All', month=None):
        return self._database.all(search, category, month)

    def history_months(self):
        return self._database.history_months()

    def summary(self):
        return self._database.totals()

    def get_budget(self, month):
        return self._database.get_budget(month)

    def set_budget(self, month, amount):
        from decimal import Decimal, InvalidOperation
        try:
            value = Decimal(str(amount))
            if not value.is_finite() or not 0 <= value <= Decimal('999999999999') or value != value.quantize(Decimal('0.01')):
                raise ValueError('Enter a nonnegative budget with at most two decimal places.')
        except InvalidOperation:
            raise ValueError('Enter a valid budget amount.') from None
        self._database.set_budget(month, int(value * 100))

    def monthly_summary(self, month):
        return self._database.totals(month)
