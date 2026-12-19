from utils.security import verify_password
from models.entities import User

class AuthService:
    def __init__(self, db): self.db = db

    def login(self, username: str, password: str):
        username = username.strip()
        if not username or not password:
            raise ValueError("Username dan password wajib diisi.")
        with self.db.connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if not row or not verify_password(password, row["salt"], row["password_hash"]):
            raise ValueError("Username atau password tidak sesuai.")
        return User(row["id"], row["username"], row["full_name"], row["role"])
