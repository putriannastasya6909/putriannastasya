from __future__ import annotations

from typing import Dict, Optional
from models.user import BaseEntity


class Category(BaseEntity):
    """Model entitas kategori produk toko buku."""

    def __init__(
        self,
        category_id: Optional[int],
        name: str,
        description: str = "",
        is_book_category: bool = True,
        product_count: int = 0,
    ) -> None:
        super().__init__(category_id)
        self._name: str = ""
        self._description: str = description.strip()
        self._is_book_category: bool = bool(is_book_category)
        self._product_count: int = max(0, int(product_count))
        self.name = name

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Nama kategori minimal 2 karakter.")
        self._name = cleaned

    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, value: str) -> None:
        self._description = value.strip()

    @property
    def is_book_category(self) -> bool:
        return self._is_book_category

    @is_book_category.setter
    def is_book_category(self, value: bool) -> None:
        self._is_book_category = bool(value)

    @property
    def product_count(self) -> int:
        return self._product_count

    def to_dict(self) -> Dict[str, object]:
        return {
            "id": self._id,
            "name": self._name,
            "description": self._description,
            "is_book_category": self._is_book_category,
            "product_count": self._product_count,
        }
