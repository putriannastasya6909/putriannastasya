from abc import ABC, abstractmethod
from typing import List


class User(ABC):
    """Abstract base class merepresentasikan pengguna sistem MEDICARE PHARMACY."""

    def __init__(
        self,
        user_id: int,
        full_name: str,
        email: str,
        phone: str = "",
        address: str = "",
        created_at: str = "",
    ) -> None:
        self._id = user_id
        self._full_name = full_name
        self._email = email
        self._phone = phone
        self._address = address
        self._created_at = created_at

    @property
    def id(self) -> int:
        return self._id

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
    def created_at(self) -> str:
        return self._created_at

    @abstractmethod
    def get_role(self) -> str:
        """Mengembalikan kode role pengguna."""

    @abstractmethod
    def get_permissions(self) -> List[str]:
        """Mengembalikan daftar hak akses pengguna secara polimorfik."""

    def can_access_admin(self) -> bool:
        return False


class Admin(User):
    """Subclass Administrator dengan akses manajemen produk, stok, pesanan, dan laporan."""

    def get_role(self) -> str:
        return "admin"

    def get_permissions(self) -> List[str]:
        return [
            "manage_products",
            "manage_categories",
            "manage_stock",
            "view_customers",
            "manage_orders",
            "view_reports",
        ]

    def can_access_admin(self) -> bool:
        return True


class Customer(User):
    """Subclass Customer dengan akses katalog, keranjang, checkout simulasi, dan riwayat pesanan."""

    def get_role(self) -> str:
        return "customer"

    def get_permissions(self) -> List[str]:
        return [
            "browse_catalog",
            "manage_cart",
            "checkout_simulation",
            "view_own_orders",
            "edit_profile",
        ]
