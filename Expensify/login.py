from PyQt6.QtWidgets import (QDialog, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QLineEdit, QPushButton, QFrame, QMessageBox, QStackedWidget)
from PyQt6.QtCore import Qt
from gui import brand_icon
from auth import Accounts
import sqlite3

class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.accounts = Accounts()
        self.email = None
        self.setWindowTitle('Expensify — Account Access')
        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.WindowMinimizeButtonHint
            | Qt.WindowType.WindowMaximizeButtonHint
            | Qt.WindowType.WindowCloseButtonHint
        )
        self.resize(1000, 700)
        self.setStyleSheet('''QDialog {background:#f7f7fc;} QFrame#brand {background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #8755d3,stop:1 #28204d);border-radius:14px;} QFrame#form {background:white;border-radius:14px;} QLabel {font-family:Segoe UI;color:#28204d;font-size:14px;} QLineEdit {border:1px solid #d8d3e6;border-radius:8px;padding:10px;color:#28204d;background:white;} QPushButton {background:#7045b8;color:white;border:0;border-radius:8px;padding:11px;font-weight:bold;} QPushButton:hover {background:#5633ad;} QPushButton#link {background:transparent;color:#7045b8;}''')
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        container = QWidget()
        container.setFixedSize(950, 620)
        main_layout.addWidget(container, alignment=Qt.AlignmentFlag.AlignCenter)
        outer = QHBoxLayout(container)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(8)
        brand = QFrame(); brand.setObjectName('brand'); left = QVBoxLayout(brand); left.setContentsMargins(30,30,30,30)
        left.addStretch(); logo = QLabel(); logo.setPixmap(brand_icon(64)); left.addWidget(logo)
        for text, size in [('Expensify',30),('Every peso has a purpose.',19),('Build better spending habits with a clear view of your everyday expenses.',15),('✓  Plan your monthly budget',14),('✓  Organize your expenses',14),('✓  See where your money goes',14)]:
            label=QLabel(text); label.setWordWrap(True); label.setStyleSheet(f'color:white;font-size:{size}px;background:transparent;'); left.addWidget(label); left.addSpacing(8)
        left.addStretch(); outer.addWidget(brand,1)
        self.stack=QStackedWidget(); outer.addWidget(self.stack,1)
        self.signin=self.page('Welcome Back','Sign in to continue managing your expenses.', [('Email Address',False),('Password',True)], 'Sign In', self.do_login, [('Forgot password?',2),('New to Expensify? Create account',1)])
        self.signup=self.page('Create Account','Start organizing your spending today.', [('Full Name',False),('Email Address',False),('Password',True),('Confirm Password',True)], 'Create Account',self.do_register,[('Already registered? Sign in',0)])
        self.recover=self.page('Forgot Password?','Use the recovery code saved when you registered.', [('Email Address',False),('Recovery Code',True),('New Password',True),('Confirm Password',True)],'Reset Password',self.do_reset,[('Back to sign in',0)])

    def page(self,title,subtitle,fields,action,callback,links):
        frame=QFrame(); frame.setObjectName('form'); layout=QVBoxLayout(frame); layout.setContentsMargins(28,24,28,24); layout.setSpacing(8); layout.addStretch()
        heading=QLabel(title); heading.setStyleSheet('font-size:25px;font-weight:bold;'); layout.addWidget(heading)
        info=QLabel(subtitle); info.setWordWrap(True); layout.addWidget(info); layout.addSpacing(10)
        inputs=[]
        for name,secret in fields:
            layout.addWidget(QLabel(name)); field=QLineEdit(); field.setPlaceholderText(name)
            if secret: field.setEchoMode(QLineEdit.EchoMode.Password)
            layout.addWidget(field); inputs.append(field)
        button=QPushButton(action); button.clicked.connect(callback); layout.addWidget(button)
        for text,index in links:
            link=QPushButton(text); link.setObjectName('link'); link.clicked.connect(lambda checked=False,i=index:self.stack.setCurrentIndex(i)); layout.addWidget(link)
        layout.addStretch(); self.stack.addWidget(frame); return inputs

    def values(self,fields): return [f.text() for f in fields]
    def error(self,error): QMessageBox.warning(self,'Expensify',str(error))
    def show_code(self,code):
        box=QMessageBox(self); box.setWindowTitle('Save your recovery code'); box.setText('Keep this code somewhere safe. It is needed to reset your password.'); box.setDetailedText(code); box.exec()
    def do_login(self):
        email,password=self.values(self.signin)
        try:
            if not self.accounts.login(email,password): raise ValueError('Incorrect email or password.')
        except (ValueError,sqlite3.Error) as error: self.error(error); return
        self.email=email.strip().lower(); self.accept()
    def do_register(self):
        name,email,password,confirm=self.values(self.signup)
        try:
            if password!=confirm: raise ValueError('Passwords do not match.')
            code=self.accounts.register(name,email,password)
        except (ValueError,sqlite3.Error) as error: self.error(error); return
        self.show_code(code); self.signin[0].setText(email); self.stack.setCurrentIndex(0)
        for field in self.signup: field.clear()
    def do_reset(self):
        email,code,password,confirm=self.values(self.recover)
        try:
            if password!=confirm: raise ValueError('Passwords do not match.')
            new_code=self.accounts.reset(email,code,password)
        except (ValueError,sqlite3.Error) as error: self.error(error); return
        self.show_code(new_code); self.stack.setCurrentIndex(0)
        for field in self.recover: field.clear()