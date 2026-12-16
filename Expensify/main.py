import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication, QMessageBox, QDialog
from gui import ExpensifyWindow
from login import LoginDialog
from database import ExpenseDatabase


def main():
    app = QApplication(sys.argv)
    while True:
        try:
            login = LoginDialog()
            if login.exec() != QDialog.DialogCode.Accepted:
                return 0
            path = Path(__file__).with_name('expensify.db')
            logged_out = False

            def logout():
                nonlocal logged_out
                answer = QMessageBox.question(window, 'Confirm Logout', 'Are you sure you want to log out?',
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No)
                if answer == QMessageBox.StandardButton.Yes:
                    logged_out = True
                    window.close()

            window = ExpensifyWindow(ExpenseDatabase(path, login.email), on_logout=logout)
            window.show()
            result = app.exec()
            window.deleteLater()
            login.deleteLater()
            if not logged_out:
                return result
        except Exception as error:
            QMessageBox.critical(None, 'Startup Error', str(error))
            return 1


if __name__ == '__main__':
    sys.exit(main())
