from __future__ import annotations

from abc import ABC, abstractmethod
import hashlib
import re
from typing import Dict, List, Optional


class BaseEntity(ABC):
    """Abstract base class untuk seluruh entitas domain dalam sistem Bookstore."""

    def __init__(self, entity_id: Optional[int] = None) -> None:
        self._id: Optional[int] = entity_id

    @property
    def id(self) -> Optional[int]:
        return self._id

    @id.setter
    def id(self, value: Optional[int]) -> None:
        if value is not None and value <= 0:
            raise ValueError("ID entitas harus bernilai positif.")
        self._id = value

    @abstractmethod
    def to_dict(self) -> Dict[str, object]:
        """Mengubah objek entitas menjadi dictionary serializable."""
        raise NotImplementedError


class User(BaseEntity, ABC):
    """Abstract base class untuk pengguna sistem (Admin dan Customer)."""

    EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

    def __init__(
        self,
        user_id: Optional[int],
        full_name: str,
        email: str,
        password_hash: str,
        phone: str = "",
        address: str = "",
        created_at: Optional[str] = None,
    ) -> None:
        super().__init__(user_id)
        self._full_name: str = ""
        self._email: str = ""
        self._password_hash: str = password_hash
        self._phone: str = phone.strip()
        self._address: str = address.strip()
        self._created_at: Optional[str] = created_at

        self.full_name = full_name
        self.email = email

    @property
    def full_name(self) -> str:
        return self._full_name

    @full_name.setter
    def full_name(self, value: str) -> None:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Nama lengkap minimal 2 karakter.")
        self._full_name = cleaned

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        cleaned = value.strip().lower()
        if not self.EMAIL_REGEX.match(cleaned):
            raise ValueError("Format email tidak valid.")
        self._email = cleaned

    @property
    def password_hash(self) -> str:
        return self._password_hash

    @property
    def phone(self) -> str:
        return self._phone

    @phone.setter
    def phone(self, value: str) -> None:
        self._phone = value.strip()

    @property
    def address(self) -> str:
        return self._address

    @address.setter
    def address(self, value: str) -> None:
        self._address = value.strip()

    @property
    def created_at(self) -> Optional[str]:
        return self._created_at

    @staticmethod
    def hash_password(plain_password: str, salt: str = "bookstore_oop_2026") -> str:
        if len(plain_password) < 4:
            raise ValueError("Kata sandi minimal 4 karakter.")
        payload = f"{salt}:{plain_password}".encode("utf-8")
        return hashlib.sha256(payload).hexdigest()

    def verify_password(self, plain_password: str) -> bool:
        if not plain_password:
            return False
        payload = f"bookstore_oop_2026:{plain_password}".encode("utf-8")
        return hashlib.sha256(payload).hexdigest() == self._password_hash

    @property
    @abstractmethod
    def role(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def get_role_permissions(self) -> List[str]:
        """Polimorfisme hak akses berdasarkan jenis pengguna."""
        raise NotImplementedError

    @abstractmethod
    def get_dashboard_title(self) -> str:
        """Polimorfisme judul dashboard sesuai peran pengguna."""
        raise NotImplementedError

    def can_manage_store(self) -> bool:
        return False

    def to_dict(self) -> Dict[str, object]:
        return {
            "id": self._id,
            "full_name": self._full_name,
            "email": self._email,
            "role": self.role,
            "phone": self._phone,
            "address": self._address,
            "created_at": self._created_at,
        }


class Admin(User):
    """Entitas Administrator dengan hak penuh mengelola toko, produk, kategori, dan pesanan."""

    @property
    def role(self) -> str:
        return "admin"

    def get_role_permissions(self) -> List[str]:
        return [
            "view_admin_dashboard",
            "manage_products",
            "manage_categories",
            "manage_stock",
            "view_customers",
            "manage_orders",
            "view_sales_report",
        ]

    def get_dashboard_title(self) -> str:
        return f"Panel Administrator — {self._full_name}"

    def can_manage_store(self) -> bool:
        return True


class Customer(User):
    """Entitas Pelanggan yang dapat menjelajahi katalog, mengelola keranjang, dan checkout."""

    @property
    def role(self) -> str:
        return "customer"

    def get_role_permissions(self) -> List[str]:
        return [
            "browse_catalog",
            "search_filter_products",
            "manage_cart",
            "checkout",
            "view_order_history",
            "manage_profile",
        ]

    def get_dashboard_title(self) -> str:
        return f"Selamat Datang, {self._full_name}"
