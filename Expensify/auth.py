from contextlib import closing
import hashlib
import hmac
import secrets
import sqlite3
import re
from pathlib import Path

class Accounts:
    def __init__(self, path=None):
        self.path = path or Path(__file__).with_name('expensify.db')
        with closing(sqlite3.connect(self.path)) as con, con:
            con.execute('CREATE TABLE IF NOT EXISTS users (email TEXT PRIMARY KEY, name TEXT NOT NULL, password TEXT NOT NULL, recovery TEXT NOT NULL)')

    @staticmethod
    def hash_secret(value):
        salt = secrets.token_hex(16)
        return salt + ':' + hashlib.pbkdf2_hmac('sha256', value.encode(), bytes.fromhex(salt), 600000).hex()

    @staticmethod
    def verify(value, stored):
        salt, digest = stored.split(':')
        actual = hashlib.pbkdf2_hmac('sha256', value.encode(), bytes.fromhex(salt), 600000).hex()
        return hmac.compare_digest(actual, digest)

    def register(self, name, email, password):
        email = email.strip().lower()
        if not name.strip() or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email):
            raise ValueError('Enter your name and a valid email address.')
        if len(password) < 8:
            raise ValueError('Use at least eight characters for your password.')
        code = secrets.token_urlsafe(24)
        try:
            with closing(sqlite3.connect(self.path)) as con, con:
                con.execute('INSERT INTO users(email,name,password,recovery) VALUES (?,?,?,?)', (email, name.strip(), self.hash_secret(password), self.hash_secret(code)))
        except sqlite3.IntegrityError:
            raise ValueError('An account already exists for this email.') from None
        return code

    def login(self, email, password):
        with closing(sqlite3.connect(self.path)) as con, con:
            row = con.execute('SELECT password FROM users WHERE email=?', (email.strip().lower(),)).fetchone()
        return bool(row and self.verify(password, row[0]))

    def reset(self, email, code, password):
        if len(password) < 8:
            raise ValueError('Use at least eight characters for your password.')
        with closing(sqlite3.connect(self.path)) as con, con:
            row = con.execute('SELECT recovery FROM users WHERE email=?', (email.strip().lower(),)).fetchone()
            if not row or not self.verify(code.strip(), row[0]):
                raise ValueError('Invalid email or recovery code.')
            new_code = secrets.token_urlsafe(24)
            con.execute('UPDATE users SET password=?, recovery=? WHERE email=?', (self.hash_secret(password), self.hash_secret(new_code), email.strip().lower()))
        return new_code
