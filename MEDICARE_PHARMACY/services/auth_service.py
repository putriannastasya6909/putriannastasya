from datetime import datetime
from typing import List, Optional
from database import DatabaseManager
from models import Admin, Customer, User
from .base_service import BaseService


class AuthService(BaseService):
    """Menangani autentikasi login, registrasi customer, dan pemetaan role OOP."""

    def __init__(self, db_manager: DatabaseManager) -> None:
        super().__init__(db_manager)

    def _row_to_user(self, row) -> User:
        if row["role"] == "admin":
            return Admin(
                user_id=row["id"],
                full_name=row["full_name"],
                email=row["email"],
                phone=row["phone"],
                address=row["address"],
                created_at=row["created_at"],
            )
        return Customer(
            user_id=row["id"],
            full_name=row["full_name"],
            email=row["email"],
            phone=row["phone"],
            address=row["address"],
            created_at=row["created_at"],
        )

    def login(self, email: str, password: str) -> User:
        cleaned_email = email.strip().lower()
        if not cleaned_email or not password:
            raise ValueError("Email dan password wajib diisi.")

        with self._db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE LOWER(email) = ?",
                (cleaned_email,),
            ).fetchone()

        if not row or not DatabaseManager.verify_password(password, row["password_hash"]):
            raise ValueError("Email atau kata sandi tidak sesuai.")

        return self._row_to_user(row)

    def register_customer(
        self, full_name: str, email: str, phone: str, password: str
    ) -> Customer:
        cleaned_name = full_name.strip()
        cleaned_email = email.strip().lower()
        cleaned_phone = phone.strip()

        if len(cleaned_name) < 2:
            raise ValueError("Nama lengkap minimal 2 karakter.")
        if "@" not in cleaned_email:
            raise ValueError("Format email tidak valid.")
        if len(password) < 6:
            raise ValueError("Kata sandi minimal 6 karakter.")

        pw_hash = DatabaseManager.hash_password(password)
        now = datetime.now().isoformat(timespec="seconds")

        with self._db.get_connection() as conn:
            exists = conn.execute(
                "SELECT id FROM users WHERE LOWER(email) = ?",
                (cleaned_email,),
            ).fetchone()
            if exists:
                raise ValueError("Email sudah terdaftar.")

            cur = conn.execute(
                """
                INSERT INTO users (full_name, email, phone, address, password_hash, role, created_at)
                VALUES (?, ?, ?, '', ?, 'customer', ?)
                """,
                (cleaned_name, cleaned_email, cleaned_phone, pw_hash, now),
            )
            user_id = cur.lastrowid

        return Customer(
            user_id=int(user_id),
            full_name=cleaned_name,
            email=cleaned_email,
            phone=cleaned_phone,
            address="",
            created_at=now,
        )

    def update_profile(
        self, user_id: int, full_name: str, phone: str, address: str
    ) -> Optional[User]:
        with self._db.get_connection() as conn:
            conn.execute(
                "UPDATE users SET full_name = ?, phone = ?, address = ? WHERE id = ?",
                (full_name.strip(), phone.strip(), address.strip(), user_id),
            )
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return self._row_to_user(row) if row else None

    def list_customers(self) -> List[Customer]:
        with self._db.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM users WHERE role = 'customer' ORDER BY id DESC"
            ).fetchall()
        return [
            Customer(
                user_id=r["id"],
                full_name=r["full_name"],
                email=r["email"],
                phone=r["phone"],
                address=r["address"],
                created_at=r["created_at"],
            )
            for r in rows
        ]
