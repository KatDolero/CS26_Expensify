from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation

CATEGORIES = ('Food', 'Transport', 'School', 'Utilities', 'Other')

@dataclass
class Expense:
    expense_id: str
    description: str
    category: str
    amount_cents: int
    date: str

    @classmethod
    def from_input(cls, expense_id, description, category, amount, date):
        expense_id, description = str(expense_id or "").strip(), description.strip()
        if not description:
            raise ValueError('Description is required.')
        if category not in CATEGORIES:
            raise ValueError('Choose a valid category.')
        try:
            money = Decimal(str(amount))
        except (InvalidOperation, ValueError):
            raise ValueError('Amount must be a number.') from None
        if money.is_finite() and money > Decimal('999999999999'):
            raise ValueError('Amount is too large (maximum is 999,999,999,999.00).')
        if not money.is_finite() or money < 0 or money != money.quantize(Decimal('0.01')):
            raise ValueError('Amount must be nonnegative with at most two decimal places.')
        cents = int(money * 100)
        try:
            parsed = datetime.strptime(date, '%Y-%m-%d')
        except ValueError:
            raise ValueError('Date must be valid and use YYYY-MM-DD.') from None
        if parsed.strftime('%Y-%m-%d') != date:
            raise ValueError('Date must use YYYY-MM-DD.')
        return cls(expense_id, description, category, cents, date)

    @property
    def amount(self):
        return f'{self.amount_cents / 100:.2f}'
