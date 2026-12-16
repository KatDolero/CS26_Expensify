import sqlite3
from datetime import date
from PyQt6.QtCore import Qt, QDate, QSize, QRectF, QPointF, QTimer
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QPen, QFont, QPainterPath
from PyQt6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QGridLayout,
    QLabel, QPushButton, QLineEdit, QComboBox, QDateEdit, QTableWidget, QTableWidgetItem,
    QHeaderView, QStackedWidget, QFrame, QMessageBox, QAbstractItemView, QSizePolicy, QApplication, QScrollArea, QProgressBar, QInputDialog)
from models import CATEGORIES
from expense_manager import ExpenseManager

STYLE = '''
QMainWindow, QWidget { background: #f7f7fc; color: #252044; font-family: Segoe UI, Arial; font-size: 13px; }
QFrame#sidebar { background: #28204d; border: none; }
QFrame#sidebar QLabel { color: white; background: transparent; }
QPushButton#nav { background: transparent; color: #eee9ff; text-align: left; padding: 9px; border: none; border-radius: 9px; }
QPushButton#nav:hover { background: #55438e; }
QPushButton#nav[active="true"] { background: #7045b8; color: white; font-weight: bold; }
QPushButton#primary { background: #6b46c1; color: white; border: none; padding: 11px 18px; border-radius: 8px; font-weight: bold; }
QPushButton#primary:hover { background: #5633ad; }
QPushButton#secondary { background: #ece7f8; color: #422c80; padding: 10px 16px; border: none; border-radius: 8px; }
QPushButton#danger { background: #fff0f0; color: #b42335; padding: 10px 16px; border: none; border-radius: 8px; }
QFrame#card QLabel { background: transparent; }
QProgressBar { background: #eee9fa; border: none; border-radius: 6px; }
QProgressBar::chunk { background: #7045c4; border-radius: 6px; }
QFrame#card { background: white; border: 1px solid #e8e5f2; border-radius: 14px; }
QLineEdit, QComboBox, QDateEdit { background: white; border: 1px solid #d8d3e6; padding: 6px; border-radius: 7px; min-height: 23px; }
QTableWidget { background: white; border: 1px solid #e8e5f2; border-radius: 8px; gridline-color: #f0edf6; }
QHeaderView::section { background: #eee9fa; padding: 6px; border: none; font-weight: bold; }
'''

def make_icon(kind, color='#eee9ff', size=28):
    pix = QPixmap(size, size)
    pix.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(QPen(QColor(color), 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    k = size / 28
    painter.scale(k, k)
    if kind == 'home':
        path = QPainterPath(); path.moveTo(4, 13); path.lineTo(14, 4); path.lineTo(24, 13)
        painter.drawPath(path); painter.drawRoundedRect(QRectF(7, 12, 14, 12), 1, 1)
        painter.drawRect(QRectF(12, 17, 4, 7))
    elif kind == 'add':
        painter.drawRoundedRect(QRectF(4, 4, 20, 20), 4, 4)
        painter.drawLine(14, 9, 14, 19); painter.drawLine(9, 14, 19, 14)
    elif kind == 'list':
        painter.drawRoundedRect(QRectF(5, 4, 18, 20), 3, 3)
        for y in (10, 15, 20):
            painter.drawLine(9, y, 19, y)
    elif kind == 'report':
        painter.setBrush(QColor(color))
        for x, y, h in ((5, 15, 9), (12, 10, 14), (19, 5, 19)):
            painter.drawRoundedRect(QRectF(x, y, 5, h), 1, 1)
    elif kind == 'exit':
        painter.drawLine(5, 5, 5, 23); painter.drawLine(5, 5, 14, 5); painter.drawLine(5, 23, 14, 23)
        painter.drawLine(11, 14, 24, 14); painter.drawLine(19, 9, 24, 14); painter.drawLine(19, 19, 24, 14)
    elif kind == 'wallet':
        painter.drawRoundedRect(QRectF(3, 8, 22, 16), 4, 4)
        painter.drawLine(6, 8, 19, 4)
        painter.setBrush(QColor(color)); painter.drawRoundedRect(QRectF(17, 13, 10, 7), 2, 2)
        painter.setPen(Qt.PenStyle.NoPen); painter.setBrush(QColor('#28204d')); painter.drawEllipse(QPointF(21, 16.5), 1.2, 1.2)
    elif kind == 'history':
        painter.drawArc(QRectF(4, 4, 20, 20), 20 * 16, 310 * 16)
        painter.drawLine(14, 8, 14, 14); painter.drawLine(14, 14, 19, 17)
    elif kind == 'edit':
        painter.drawLine(6, 22, 9, 15); painter.drawLine(9, 15, 20, 4)
        painter.drawLine(20, 4, 24, 8); painter.drawLine(24, 8, 13, 19)
        painter.drawLine(13, 19, 6, 22); painter.drawLine(17, 7, 21, 11)
    elif kind == 'delete':
        painter.drawLine(4, 7, 24, 7); painter.drawRect(QRectF(8, 7, 12, 17))
        painter.drawLine(11, 4, 17, 4); painter.drawLine(12, 11, 12, 20); painter.drawLine(16, 11, 16, 20)
    painter.end()
    return QIcon(pix)


def brand_icon(size=56):
    pix = QPixmap(size, size)
    pix.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.scale(size / 56, size / 56)
    painter.setPen(QPen(QColor('#f5edff'), 2.5))
    painter.setBrush(QColor('#7b43c6'))
    painter.drawRoundedRect(QRectF(5, 14, 44, 35), 8, 8)
    painter.drawLine(9, 14, 37, 7)
    painter.setPen(QPen(QColor('#f5edff'), 1.5))
    painter.setBrush(QColor('#a36df0'))
    painter.drawRoundedRect(QRectF(32, 27, 20, 13), 4, 4)
    painter.setPen(QColor('white'))
    font = QFont('Segoe UI', 11, QFont.Weight.Bold)
    painter.setFont(font)
    painter.drawText(QRectF(33, 26, 18, 15), Qt.AlignmentFlag.AlignCenter, '₱')
    painter.end()
    return pix

class CategoryPieChart(QWidget):
    COLORS = [
        '#7045c4',
        '#a778e6',
        '#4d96d9',
        '#f0aa64',
        '#58bba0'
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.values = {}
        self.setMinimumSize(420, 210)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

    def set_values(self, values):
        self.values = {
            category: int(values.get(category, 0))
            for category in CATEGORIES
        }
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        width = self.width()
        height = self.height()
        total = sum(self.values.values())
        items = sorted(
            self.values.items(),
            key=lambda item: item[1],
            reverse=True
        )

        diameter = min(height - 24, width * 0.36, 200)
        pie = QRectF(
            10,
            (height - diameter) / 2,
            diameter,
            diameter
        )

        painter.setPen(Qt.PenStyle.NoPen)
        if total > 0:
            start = 90 * 16
            positive_items = [
                item for item in items if item[1] > 0
            ]

            for index, (name, value) in enumerate(
                positive_items
            ):
                color = QColor(self.COLORS[index])
                painter.setBrush(color)
                span = round(value / total * 360 * 16)
                if index == len(positive_items) - 1:
                    span = 90 * 16 + 360 * 16 - start
                painter.drawPie(pie, start, span)
                start += span

        else:
            painter.setBrush(QColor('#eee9fa'))
            painter.drawEllipse(pie)
            painter.setPen(QColor('#706887'))
            painter.setFont(QFont('Segoe UI', 10))
            painter.drawText(
                pie,
                Qt.AlignmentFlag.AlignCenter,
                'No expenses'
            )

        legend_x = pie.right() + 24
        legend_width = max(1, width - legend_x - 12)
        row_height = min(34, (height - 32) / 5)
        y = 5
        for index, (name, value) in enumerate(items):
            color = QColor(self.COLORS[index])
            percentage = (
                value / total * 100 if total > 0 else 0
            )

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(color)
            painter.drawRoundedRect(
                QRectF(legend_x, y + 4, 10, 10),
                2, 2
            )

            painter.setPen(QColor('#352260'))
            painter.setFont(QFont('Segoe UI', 9))
            painter.drawText(
                QRectF(
                    legend_x + 17,
                    y,
                    legend_width * 0.48,
                    18
                ),
                Qt.AlignmentFlag.AlignVCenter,
                name
            )

            painter.drawText(
                QRectF(
                    legend_x + legend_width * 0.50,
                    y,
                    legend_width * 0.50,
                    18
                ),
                Qt.AlignmentFlag.AlignRight
                | Qt.AlignmentFlag.AlignVCenter,
                f'₱{value / 100:,.2f}'
            )

            bar_width = max(1, legend_width - 43)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor('#eee9fa'))
            painter.drawRoundedRect(
                QRectF(
                    legend_x,
                    y + 21,
                    bar_width,
                    6
                ),
                3, 3
            )

            if percentage > 0:
                painter.setBrush(color)
                painter.drawRoundedRect(
                    QRectF(
                        legend_x,
                        y + 21,
                        bar_width * percentage / 100,
                        6
                    ),
                    3, 3
                )

            painter.setPen(QColor('#706887'))
            painter.setFont(QFont('Segoe UI', 8))
            painter.drawText(
                QRectF(
                    legend_x + bar_width + 4,
                    y + 16,
                    39,
                    16
                ),
                Qt.AlignmentFlag.AlignRight
                | Qt.AlignmentFlag.AlignVCenter,
                f'{percentage:.0f}%'
            )

            y += row_height

        painter.setPen(QPen(QColor('#e8e5f2'), 1))
        painter.drawLine(
            QPointF(legend_x, y + 3),
            QPointF(legend_x + legend_width, y + 3)
        )

        painter.setPen(QColor('#352260'))
        painter.setFont(
            QFont('Segoe UI', 10, QFont.Weight.Bold)
        )

        painter.drawText(
            QRectF(legend_x, y + 7, legend_width, 20),
            Qt.AlignmentFlag.AlignLeft,
            'Total Spending'
        )

        painter.drawText(
            QRectF(legend_x, y + 7, legend_width, 20),
            Qt.AlignmentFlag.AlignRight,
            f'₱{total / 100:,.2f}'
        )

        painter.end()


class ExpensifyWindow(QMainWindow):
    def __init__(self, database=None, on_logout=None):
        super().__init__()

        self.manager = ExpenseManager(database)
        self.editing_id = None

        self.setWindowTitle('Expensify — Expense Tracking System')
        self.setMinimumSize(640, 420)
        self.setWindowState(Qt.WindowState.WindowMaximized)
        self.setStyleSheet(STYLE)

        root = QWidget()
        self.setCentralWidget(root)
        outer = QHBoxLayout(root); outer.setContentsMargins(0,0,0,0); outer.setSpacing(0)
        sidebar = QFrame(); sidebar.setObjectName('sidebar'); sidebar.setFixedWidth(190)
        side = QVBoxLayout(sidebar); side.setContentsMargins(12,16,12,16); side.setSpacing(7)
        self.setWindowIcon(make_icon('wallet', '#6b46c1', 64))
        brand_row = QHBoxLayout(); brand_row.setSpacing(9)
        logo = QLabel(); logo.setPixmap(brand_icon(36)); logo.setFixedSize(36, 36)
        brand_text = QVBoxLayout(); brand_text.setSpacing(2)
        brand = QLabel('Expensify'); brand.setStyleSheet('font-size: 19px; font-weight: bold;')
        subtitle = QLabel('Expense Tracking System'); subtitle.setStyleSheet('font-size: 10px; color: #ccc3ed;')
        brand_text.addWidget(brand); brand_text.addWidget(subtitle)
        brand_row.addWidget(logo); brand_row.addLayout(brand_text)
        side.addLayout(brand_row); side.addSpacing(16)
        self.stack = QStackedWidget()
        self.nav_buttons = []
        for label, icon_name, index in [('Dashboard','home',0), ('Add Expense','add',1),
                                        ('View Expenses','list',2), ('Reports','report',3), ('Monthly History','history',4)]:
            btn = QPushButton('  ' + label)
            btn.setIcon(make_icon(icon_name)); btn.setIconSize(QSize(22,22))
            btn.setObjectName('nav'); btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked=False, i=index: self.new_expense() if i == 1 else self.navigate(i))
            side.addWidget(btn); self.nav_buttons.append(btn)
        side.addStretch()
        exit_btn = QPushButton('  Log Out'); exit_btn.setIcon(make_icon('exit'))
        exit_btn.setIconSize(QSize(22,22)); exit_btn.setObjectName('nav')
        exit_btn.clicked.connect(on_logout if on_logout is not None else self.close); side.addWidget(exit_btn)
        outer.addWidget(sidebar); outer.addWidget(self.stack, 1)
        self.dashboard = self.build_dashboard(); self.form = self.build_form()
        self.expenses_page = self.build_expenses(); self.reports_page = self.build_reports(); self.history_page = self.build_history()
        for page in (self.dashboard, self.form, self.expenses_page, self.reports_page, self.history_page):
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.Shape.NoFrame)
            scroll.setWidget(page)
            self.stack.addWidget(scroll)
        self.refresh()
        self.navigate(0)
        self.month_timer = QTimer(self); self.month_timer.timeout.connect(self.check_month); self.month_timer.start(1000)

    def page(self, title, subtitle):
        container = QWidget(); layout = QVBoxLayout(container)
        layout.setContentsMargins(18,14,18,16); layout.setSpacing(10)
        heading = QLabel(title); heading.setStyleSheet('font-size: 24px; font-weight: bold;')
        layout.addWidget(heading)
        info = QLabel(subtitle); info.setStyleSheet('color: #736b88;'); layout.addWidget(info)
        return container, layout

    def card(self, title, value):
        frame = QFrame(); frame.setObjectName('card'); frame.setMinimumHeight(78)
        layout = QVBoxLayout(frame); layout.setContentsMargins(12,9,12,9)
        icon_kind = {'Total Expenses':'wallet', 'Total Transactions':'list', 'Most Spent Category':'report'}.get(title, 'wallet')
        title_row = QHBoxLayout(); title_row.setSpacing(10)
        symbol = QLabel(); symbol.setPixmap(make_icon(icon_kind, '#6b46c1', 30).pixmap(30,30))
        caption = QLabel(title); caption.setStyleSheet('color: #706887; font-size: 13px;')
        title_row.addWidget(symbol); title_row.addWidget(caption); title_row.addStretch()
        layout.addLayout(title_row)
        value_label = QLabel(value); value_label.setStyleSheet('font-size: 20px; font-weight: bold; color: #352260;')
        value_label.setWordWrap(True); layout.addWidget(value_label)
        return frame, value_label

    def build_dashboard(self):
        page, layout = self.page('Dashboard', date.today().strftime('Overview of your expenses — %B %Y'))
        self.month = date.today().strftime('%Y-%m')
        cards = QHBoxLayout(); cards.setSpacing(10)
        budget_card, self.budget_label = self.card('Monthly Budget', 'Not set')
        edit = QPushButton(); edit.setIcon(make_icon('edit', '#7045c4')); edit.setToolTip('Edit monthly budget')
        edit.setObjectName('secondary'); edit.setFixedSize(36, 30); edit.clicked.connect(self.edit_budget)
        budget_card.layout().itemAt(0).layout().addWidget(edit)
        self.total_card, self.total_label = self.card('Total Expenses', '₱0.00')
        remaining_card, self.remaining_label = self.card('Remaining Budget', '—')
        for card in (budget_card, self.total_card, remaining_card): cards.addWidget(card, 1)
        layout.addLayout(cards)
        self.count_card, self.count_label = self.card('Total Transactions', '0')
        usage, self.usage_label = self.card('Monthly Budget Usage', '—')
        self.progress = QProgressBar(); self.progress.setRange(0,100); self.progress.setTextVisible(False); self.progress.setFixedHeight(12)
        usage.layout().addWidget(self.progress)
        self.usage_details = QLabel(); self.usage_details.setWordWrap(True); usage.layout().addWidget(self.usage_details)
        self.budget_warning = QLabel(); self.budget_warning.setWordWrap(True); usage.layout().addWidget(self.budget_warning)
        self.top_card = QFrame(); self.top_card.setObjectName('card')
        top_layout = QVBoxLayout(self.top_card); top_layout.setContentsMargins(14, 10, 14, 10)
        top_layout.addWidget(QLabel('Expenses by Category'))
        self.category_chart = CategoryPieChart(); top_layout.addWidget(self.category_chart, 1)
        summaries = QVBoxLayout(); summaries.addWidget(self.count_card); summaries.addWidget(usage, 1)
        middle = QHBoxLayout(); middle.addLayout(summaries, 1); middle.addWidget(self.top_card, 2)
        layout.addLayout(middle)
        header = QLabel('◷  Recent Expenses'); header.setStyleSheet('font-size: 19px; font-weight: bold; margin-top: 2px;')
        layout.addWidget(header)
        self.recent_table = self.make_table(True); self.recent_table.setMinimumHeight(125); layout.addWidget(self.recent_table, 1)
        add = QPushButton('＋  Add New Expense'); add.setObjectName('primary'); add.clicked.connect(self.new_expense)
        layout.addWidget(add, alignment=Qt.AlignmentFlag.AlignLeft)
        return page

    def build_form(self):
        page, layout = self.page('Add Expense', 'Enter expense details and save them to the database.')
        frame = QFrame(); frame.setObjectName('card'); grid = QGridLayout(frame)
        grid.setContentsMargins(16,14,16,14); grid.setHorizontalSpacing(22); grid.setVerticalSpacing(8)
        self.desc_input = QLineEdit(); self.desc_input.setPlaceholderText('e.g. Lunch')
        self.category_input = QComboBox(); self.category_input.addItems(CATEGORIES)
        self.amount_input = QLineEdit(); self.amount_input.setPlaceholderText('e.g. 150.00')
        self.date_input = QDateEdit(); self.date_input.setCalendarPopup(True); self.date_input.setDisplayFormat('yyyy-MM-dd'); self.date_input.setDate(QDate.currentDate())
        fields = [('Description',self.desc_input),('Category',self.category_input),('Amount (PHP)',self.amount_input),('Date',self.date_input)]
        for i,(name,control) in enumerate(fields):
            label = QLabel(name); grid.addWidget(label,i,0); grid.addWidget(control,i,1)
        layout.addWidget(frame)
        actions = QHBoxLayout(); save = QPushButton('Save Expense'); save.setObjectName('primary'); save.clicked.connect(self.save_expense)
        cancel = QPushButton('Clear / Cancel'); cancel.setObjectName('secondary'); cancel.clicked.connect(self.new_expense)
        actions.addWidget(save); actions.addWidget(cancel); actions.addStretch(); layout.addLayout(actions); layout.addStretch()
        return page

    def make_table(self, actions=False):
        table = QTableWidget(0,6 if actions else 5); table.setHorizontalHeaderLabels(['ID','Description','Category','Amount (PHP)','Date'] + (['Actions'] if actions else []))
        if actions: table.setColumnWidth(5, 86)
        header = table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setMinimumSectionSize(55)
        for column, width in enumerate((65, 150, 90, 115, 100)):
            table.setColumnWidth(column, width)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        table.verticalHeader().setDefaultSectionSize(30)
        table.setMinimumHeight(125)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.verticalHeader().setVisible(False)
        return table

    def build_expenses(self):
        page, layout = self.page('View Expenses', 'Search, filter, edit, or delete your saved records.')
        filters = QHBoxLayout(); self.search_input = QLineEdit(); self.search_input.setPlaceholderText('Search ID or description...')
        self.filter_input = QComboBox(); self.filter_input.addItems(('All',)+CATEGORIES)
        self.search_input.textChanged.connect(self.refresh_expenses); self.filter_input.currentTextChanged.connect(self.refresh_expenses)
        filters.addWidget(self.search_input,3); filters.addWidget(self.filter_input,1); layout.addLayout(filters)
        self.table = self.make_table(); layout.addWidget(self.table)
        actions = QHBoxLayout()
        for label, method, style in [('＋ Add',self.new_expense,'primary'),('Edit Selected',self.edit_selected,'secondary'),('Delete Selected',self.delete_selected,'danger')]:
            btn = QPushButton(label); btn.setObjectName(style); btn.clicked.connect(method); actions.addWidget(btn)
        actions.addStretch(); layout.addLayout(actions)
        return page

    def build_reports(self):
        page, layout = self.page('Reports', 'Expense totals grouped by category.')
        self.report_table = QTableWidget(0,2); self.report_table.setHorizontalHeaderLabels(['Category','Total (PHP)'])
        self.report_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.report_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.report_table.verticalHeader().setVisible(False)
        layout.addWidget(self.report_table)
        self.report_total = QLabel('Overall total: ₱0.00'); self.report_total.setStyleSheet('font-size: 20px; font-weight: bold;')
        layout.addWidget(self.report_total)
        return page

    def build_history(self):
        page, layout = self.page('Monthly History', 'View completed months. Records are read-only.')
        self.history_selector = QComboBox()
        self.history_selector.currentTextChanged.connect(self.show_history)
        layout.addWidget(self.history_selector)
        self.history_summary = QLabel('No completed months yet.')
        self.history_summary.setWordWrap(True)
        layout.addWidget(self.history_summary)
        self.history_table = self.make_table()
        layout.addWidget(self.history_table)
        return page

    def refresh_history(self):
        previous = self.history_selector.currentText()
        self.history_selector.blockSignals(True)
        self.history_selector.clear()
        self.history_selector.addItems(self.manager.history_months())
        if previous: self.history_selector.setCurrentText(previous)
        self.history_selector.blockSignals(False)
        self.show_history(self.history_selector.currentText())

    def show_history(self, month):
        if not month:
            self.history_summary.setText('No completed months yet.')
            self.history_table.setRowCount(0)
            return
        total, count, categories = self.manager.monthly_summary(month)
        budget = self.manager.get_budget(month)
        budget_text = 'Not set' if budget is None else f'₱{budget/100:,.2f}'
        remaining = '—' if budget is None else f'₱{(budget-total)/100:,.2f}'
        self.history_summary.setText(f'{month} | Expenses: ₱{total/100:,.2f} | Transactions: {count} | Budget: {budget_text} | Remaining: {remaining}')
        self.fill_table(self.history_table, self.manager.list_expenses(month=month))

    def check_month(self):
        if self.month != date.today().strftime('%Y-%m'):
            self.refresh()

    def navigate(self, index):
        self.refresh(); self.stack.setCurrentIndex(index)
        for i, button in enumerate(self.nav_buttons):
            button.setProperty('active', 'true' if i == index else 'false')
            button.style().unpolish(button); button.style().polish(button)

    def new_expense(self):
        self.editing_id = None
        self.desc_input.clear(); self.amount_input.clear()
        self.category_input.setCurrentIndex(0); self.date_input.setDate(QDate.currentDate())
        self.navigate(1)

    def save_expense(self):
        try:
            self.manager.save(self.editing_id or '', self.desc_input.text(), self.category_input.currentText(),
                self.amount_input.text(), self.date_input.date().toString('yyyy-MM-dd'), editing=self.editing_id is not None)
        except (ValueError, sqlite3.IntegrityError, sqlite3.Error) as error:
            message = str(error)
            QMessageBox.warning(self,'Cannot Save Expense',message); return
        self.statusBar().showMessage('Expense saved successfully.', 4000)
        self.editing_id = None; self.navigate(2)

    def selected_expense(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self,'Select an Expense','Please select a row first.'); return None
        expense_id = self.table.item(row,0).text()
        return next((e for e in self.manager.list_expenses() if e.expense_id == expense_id),None)

    def edit_selected(self):
        e = self.selected_expense()
        if not e: return
        self.edit_expense(e)

    def edit_expense(self, e):
        self.editing_id = e.expense_id
        self.desc_input.setText(e.description); self.category_input.setCurrentText(e.category)
        self.amount_input.setText(e.amount); self.date_input.setDate(QDate.fromString(e.date,'yyyy-MM-dd'))
        self.navigate(1)

    def delete_selected(self):
        e = self.selected_expense()
        if not e: return
        self.delete_expense(e)

    def delete_expense(self, e):
        answer = QMessageBox.question(self,'Confirm Delete',f'Delete expense {e.expense_id}?',
             QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if answer != QMessageBox.StandardButton.Yes: return
        try: self.manager.remove(e.expense_id)
        except (ValueError, sqlite3.Error) as error:
            QMessageBox.warning(self,'Delete Failed',str(error)); return
        self.refresh()
        self.statusBar().showMessage('Expense removed successfully.', 4000)

    def fill_table(self, table, expenses):
        table.setRowCount(0)
        table.setRowCount(len(expenses))
        for row,e in enumerate(expenses):
            for col,text in enumerate((e.expense_id,e.description,e.category,f'₱{e.amount}',e.date)):
                item = QTableWidgetItem(text); table.setItem(row,col,item)

            if table.columnCount() == 6:
                cell = QWidget(); cell.setStyleSheet('background: transparent;'); buttons = QHBoxLayout(cell); buttons.setContentsMargins(2,1,2,1); buttons.setSpacing(4)
                for kind, color, action in [('edit','#7045c4',self.edit_expense), ('delete','#b42335',self.delete_expense)]:
                    btn = QPushButton(); btn.setIcon(make_icon(kind,color,20)); btn.setToolTip(kind.title() + ' expense'); btn.setFixedSize(30,26)
                    btn.setStyleSheet('background: ' + ('#ece7f8' if kind == 'edit' else '#fff0f0') + '; border: none; border-radius: 5px;')
                    btn.clicked.connect(lambda checked=False, record=e, fn=action: fn(record)); buttons.addWidget(btn)
                table.setCellWidget(row,5,cell)

    def edit_budget(self):
        current = self.manager.get_budget(self.month)
        amount, ok = QInputDialog.getText(self, 'Edit Monthly Budget', 'Budget (PHP):', text=f'{(current or 0)/100:.2f}')
        if not ok: return
        try: self.manager.set_budget(self.month, amount)
        except (ValueError, sqlite3.Error) as error:
            QMessageBox.warning(self, 'Invalid Budget', str(error)); return
        self.refresh(); self.statusBar().showMessage('Monthly budget updated successfully.', 4000)

    def refresh_expenses(self, *_):
        self.fill_table(self.table, self.manager.list_expenses(self.search_input.text(), self.filter_input.currentText()))

    def refresh(self):
        self.month = date.today().strftime('%Y-%m')
        self.dashboard.layout().itemAt(1).widget().setText(date.today().strftime('Overview of your expenses — %B %Y'))
        self.refresh_history()
        self.refresh_expenses()
        self.fill_table(self.recent_table,self.manager.list_expenses()[:6])
        total,count,category_totals = self.manager.summary()
        monthly, monthly_count, monthly_categories = self.manager.monthly_summary(self.month)
        budget = self.manager.get_budget(self.month)
        self.total_label.setText(f'₱{monthly/100:,.2f}'); self.count_label.setText(str(monthly_count))
        self.category_chart.set_values(monthly_categories)
        self.budget_label.setText('Not set' if budget is None else f'₱{budget/100:,.2f}')
        self.remaining_label.setText('—' if budget is None else f'₱{(budget-monthly)/100:,.2f}')
        self.remaining_label.setStyleSheet('font-size: 20px; font-weight: bold; color: ' + ('#b42335' if budget is not None and monthly > budget else '#16836a'))
        percent = monthly / budget * 100 if budget else 0
        self.progress.setValue(min(100, round(percent)) if budget else (100 if budget == 0 and monthly else 0))
        self.usage_label.setText(f'{percent:.0f}%' if budget else '—')
        self.usage_details.setText(f'Spent: ₱{monthly/100:,.2f}\nBudget: ' + ('Not set' if budget is None else f'₱{budget/100:,.2f}'))
        warning = 'Set a monthly budget to track usage.' if budget is None else 'Budget exceeded.' if monthly > budget else 'Budget limit reached.' if monthly == budget else 'Approaching your budget limit.' if percent >= 80 else 'Within budget.'
        self.budget_warning.setText(warning)
        self.budget_warning.setStyleSheet('color: ' + ('#b42335' if budget is not None and monthly >= budget else '#a65b12' if percent >= 80 else '#16836a'))
        self.report_table.setRowCount(len(CATEGORIES))
        for i,cat in enumerate(CATEGORIES):
            self.report_table.setItem(i,0,QTableWidgetItem(cat))
            self.report_table.setItem(i,1,QTableWidgetItem(f'₱{category_totals.get(cat,0)/100:,.2f}'))
        self.report_total.setText(f'Overall total: ₱{total/100:,.2f}')