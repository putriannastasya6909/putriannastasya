from __future__ import annotations

from typing import List, Optional
from database.database_manager import DatabaseManager
from models.user import Admin, Customer, User


class AuthService:
    """Layanan autentikasi, registrasi pelanggan, manajemen profil, dan kontrol hak akses."""

    def __init__(self, db_manager: DatabaseManager) -> None:
        self._db = db_manager
        self._current_user: Optional[User] = None

    @property
    def current_user(self) -> Optional[User]:
        return self._current_user

    def _row_to_user(self, row) -> User:
        if row["role"] == "admin":
            return Admin(
                user_id=row["id"],
                full_name=row["full_name"],
                email=row["email"],
                password_hash=row["password_hash"],
                phone=row["phone"] or "",
                address=row["address"] or "",
                created_at=row["created_at"],
            )
        return Customer(
            user_id=row["id"],
            full_name=row["full_name"],
            email=row["email"],
            password_hash=row["password_hash"],
            phone=row["phone"] or "",
            address=row["address"] or "",
            created_at=row["created_at"],
        )

    def login(self, email: str, password: str) -> User:
        cleaned_email = email.strip().lower()
        if not cleaned_email or not password:
            raise ValueError("Email dan kata sandi wajib diisi.")

        with self._db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE email = ?",
                (cleaned_email,),
            ).fetchone()

        if not row:
            raise ValueError("Akun dengan email tersebut tidak ditemukan.")

        user = self._row_to_user(row)
        if not user.verify_password(password):
            raise ValueError("Kata sandi yang Anda masukkan salah.")

        self._current_user = user
        return user

    def register_customer(
        self,
        full_name: str,
        email: str,
        password: str,
        confirm_password: str,
        phone: str = "",
        address: str = "",
    ) -> Customer:
        if password != confirm_password:
            raise ValueError("Konfirmasi kata sandi tidak cocok.")

        password_hash = User.hash_password(password)
        # Validasi melalui konstruktor Customer sebelum menyimpan ke database
        candidate = Customer(
            user_id=None,
            full_name=full_name,
            email=email,
            password_hash=password_hash,
            phone=phone,
            address=address,
        )

        with self._db.get_connection() as conn:
            existing = conn.execute(
                "SELECT id FROM users WHERE email = ?",
                (candidate.email,),
            ).fetchone()
            if existing:
                raise ValueError("Email sudah terdaftar. Silakan gunakan email lain atau masuk.")

            cursor = conn.execute(
                """
                INSERT INTO users (full_name, email, password_hash, role, phone, address)
                VALUES (?, ?, ?, 'customer', ?, ?)
                """,
                (
                    candidate.full_name,
                    candidate.email,
                    candidate.password_hash,
                    candidate.phone,
                    candidate.address,
                ),
            )
            candidate.id = cursor.lastrowid

        self._current_user = candidate
        return candidate

    def update_profile(
        self,
        user_id: int,
        full_name: str,
        phone: str,
        address: str,
    ) -> User:
        cleaned_name = full_name.strip()
        if len(cleaned_name) < 2:
            raise ValueError("Nama lengkap minimal 2 karakter.")

        with self._db.get_connection() as conn:
            conn.execute(
                """
                UPDATE users
                SET full_name = ?, phone = ?, address = ?
                WHERE id = ?
                """,
                (cleaned_name, phone.strip(), address.strip(), user_id),
            )
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()

        if not row:
            raise ValueError("Pengguna tidak ditemukan.")

        updated = self._row_to_user(row)
        if self._current_user and self._current_user.id == user_id:
            self._current_user = updated
        return updated

    def list_customers(self) -> List[Customer]:
        with self._db.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM users WHERE role = 'customer' ORDER BY created_at DESC, id DESC"
            ).fetchall()
        customers: List[Customer] = []
        for row in rows:
            user = self._row_to_user(row)
            if isinstance(user, Customer):
                customers.append(user)
        return customers

    def count_customers(self) -> int:
        with self._db.get_connection() as conn:
            return int(
                conn.execute("SELECT COUNT(*) FROM users WHERE role = 'customer'").fetchone()[0]
            )

    def logout(self) -> None:
        self._current_user = None
