from __future__ import annotations

from typing import Dict, Optional
from models.user import BaseEntity


class Product(BaseEntity):
    """Model entitas produk (Buku maupun Non-Buku seperti Stationery, Tas, Aksesori, Hobi)."""

    def __init__(
        self,
        product_id: Optional[int],
        name: str,
        category_id: int,
        author_or_brand: str,
        description: str,
        price: int,
        discount_percent: int = 0,
        stock: int = 0,
        rating: float = 4.8,
        sold_count: int = 0,
        image_path: str = "",
        is_book: bool = True,
        isbn: str = "",
        publisher: str = "",
        pages: int = 0,
        published_date: str = "",
        dimensions: str = "",
        weight_grams: int = 0,
        book_format: str = "",
        is_featured: bool = False,
        is_active: bool = True,
        category_name: str = "",
        created_at: Optional[str] = None,
    ) -> None:
        super().__init__(product_id)
        self._name: str = ""
        self._category_id: int = int(category_id)
        self._category_name: str = category_name
        self._author_or_brand: str = ""
        self._description: str = description.strip()
        self._price: int = 0
        self._discount_percent: int = 0
        self._stock: int = 0
        self._rating: float = min(5.0, max(0.0, float(rating)))
        self._sold_count: int = max(0, int(sold_count))
        self._image_path: str = image_path.strip()
        self._is_book: bool = bool(is_book)
        self._isbn: str = isbn.strip()
        self._publisher: str = publisher.strip()
        self._pages: int = max(0, int(pages or 0))
        self._published_date: str = published_date.strip()
        self._dimensions: str = dimensions.strip()
        self._weight_grams: int = max(0, int(weight_grams or 0))
        self._book_format: str = book_format.strip()
        self._is_featured: bool = bool(is_featured)
        self._is_active: bool = bool(is_active)
        self._created_at: Optional[str] = created_at

        self.name = name
        self.author_or_brand = author_or_brand
        self.price = price
        self.discount_percent = discount_percent
        self.stock = stock

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Nama produk minimal 2 karakter.")
        self._name = cleaned

    @property
    def category_id(self) -> int:
        return self._category_id

    @category_id.setter
    def category_id(self, value: int) -> None:
        if int(value) <= 0:
            raise ValueError("Kategori produk harus dipilih.")
        self._category_id = int(value)

    @property
    def category_name(self) -> str:
        return self._category_name

    @property
    def author_or_brand(self) -> str:
        return self._author_or_brand

    @author_or_brand.setter
    def author_or_brand(self, value: str) -> None:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Penulis atau merek produk wajib diisi.")
        self._author_or_brand = cleaned

    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, value: str) -> None:
        self._description = value.strip()

    @property
    def price(self) -> int:
        return self._price

    @price.setter
    def price(self, value: int) -> None:
        parsed = int(value)
        if parsed <= 0:
            raise ValueError("Harga produk harus lebih dari Rp0.")
        self._price = parsed

    @property
    def discount_percent(self) -> int:
        return self._discount_percent

    @discount_percent.setter
    def discount_percent(self, value: int) -> None:
        parsed = int(value)
        if parsed < 0 or parsed > 90:
            raise ValueError("Diskon harus berada di antara 0% sampai 90%.")
        self._discount_percent = parsed

    @property
    def stock(self) -> int:
        return self._stock

    @stock.setter
    def stock(self, value: int) -> None:
        parsed = int(value)
        if parsed < 0:
            raise ValueError("Stok produk tidak boleh negatif.")
        self._stock = parsed

    @property
    def rating(self) -> float:
        return self._rating

    @property
    def sold_count(self) -> int:
        return self._sold_count

    @property
    def image_path(self) -> str:
        return self._image_path

    @image_path.setter
    def image_path(self, value: str) -> None:
        self._image_path = value.strip()

    @property
    def is_book(self) -> bool:
        return self._is_book

    @property
    def isbn(self) -> str:
        return self._isbn

    @property
    def publisher(self) -> str:
        return self._publisher

    @property
    def pages(self) -> int:
        return self._pages

    @property
    def published_date(self) -> str:
        return self._published_date

    @property
    def dimensions(self) -> str:
        return self._dimensions

    @property
    def weight_grams(self) -> int:
        return self._weight_grams

    @property
    def book_format(self) -> str:
        return self._book_format

    @property
    def is_featured(self) -> bool:
        return self._is_featured

    @property
    def is_active(self) -> bool:
        return self._is_active

    @property
    def created_at(self) -> Optional[str]:
        return self._created_at

    @property
    def discounted_price(self) -> int:
        if self._discount_percent <= 0:
            return self._price
        return int(round(self._price * (100 - self._discount_percent) / 100))

    @property
    def discount_amount(self) -> int:
        return self._price - self.discounted_price

    @property
    def is_in_stock(self) -> bool:
        return self._stock > 0

    @property
    def stock_status_label(self) -> str:
        if self._stock <= 0:
            return "Habis"
        if self._stock <= 5:
            return f"Menipis ({self._stock})"
        return "Tersedia"

    def can_fulfill(self, quantity: int) -> bool:
        return quantity > 0 and self._stock >= quantity and self._is_active

    def to_dict(self) -> Dict[str, object]:
        return {
            "id": self._id,
            "name": self._name,
            "category_id": self._category_id,
            "category_name": self._category_name,
            "author_or_brand": self._author_or_brand,
            "description": self._description,
            "price": self._price,
            "discount_percent": self._discount_percent,
            "discounted_price": self.discounted_price,
            "stock": self._stock,
            "rating": self._rating,
            "sold_count": self._sold_count,
            "image_path": self._image_path,
            "is_book": self._is_book,
            "isbn": self._isbn,
            "publisher": self._publisher,
            "pages": self._pages,
            "published_date": self._published_date,
            "dimensions": self._dimensions,
            "weight_grams": self._weight_grams,
            "book_format": self._book_format,
            "is_featured": self._is_featured,
            "is_active": self._is_active,
            "created_at": self._created_at,
        }
