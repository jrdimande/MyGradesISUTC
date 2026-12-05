import hashlib
import hmac
import secrets
import sqlite3
from pathlib import Path


PASSWORD_ITERATIONS = 600_000
PASSWORD_SALT_BYTES = 16


class AuthStorage:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS local_user (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    username TEXT NOT NULL,
                    password_salt BLOB NOT NULL,
                    password_hash BLOB NOT NULL
                )
                """
            )

    def _connect(self):
        return sqlite3.connect(self.path)

    def has_user(self):
        with self._connect() as connection:
            return connection.execute(
                "SELECT 1 FROM local_user WHERE id = 1"
            ).fetchone() is not None

    def username(self):
        with self._connect() as connection:
            row = connection.execute(
                "SELECT username FROM local_user WHERE id = 1"
            ).fetchone()
        return row[0] if row else None

    def create_user(self, username, password):
        username = username.strip()
        if not username:
            raise ValueError("Introduza o seu nome.")
        if not password:
            raise ValueError("Introduza uma senha.")
        salt = secrets.token_bytes(PASSWORD_SALT_BYTES)
        password_hash = self._hash_password(password, salt)
        with self._connect() as connection:
            with connection:
                if connection.execute(
                    "SELECT 1 FROM local_user WHERE id = 1"
                ).fetchone():
                    raise ValueError("A conta local já foi configurada.")
                connection.execute(
                    """INSERT INTO local_user(id, username, password_salt, password_hash)
                       VALUES (1, ?, ?, ?)""",
                    (username, salt, password_hash),
                )

    def verify_password(self, password):
        with self._connect() as connection:
            row = connection.execute(
                "SELECT password_salt, password_hash FROM local_user WHERE id = 1"
            ).fetchone()
        if row is None:
            return False
        candidate = self._hash_password(password, row[0])
        return hmac.compare_digest(candidate, row[1])

    @staticmethod
    def _hash_password(password, salt):
        return hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS,
        )
