from __future__ import annotations

from typing import List, Optional
from database.database_manager import DatabaseManager
from models.category import Category
from models.product import Product


class ProductService:
    """Layanan pengelolaan katalog, kategori, pencarian, filter, pengurutan, dan stok produk."""

    def __init__(self, db_manager: DatabaseManager) -> None:
        self._db = db_manager

    @staticmethod
    def _row_to_product(row) -> Product:
        return Product(
            product_id=row["id"],
            name=row["name"],
            category_id=row["category_id"],
            author_or_brand=row["author_or_brand"],
            description=row["description"],
            price=row["price"],
            discount_percent=row["discount_percent"],
            stock=row["stock"],
            rating=row["rating"],
            sold_count=row["sold_count"],
            image_path=row["image_path"] or "",
            is_book=bool(row["is_book"]),
            isbn=row["isbn"] or "",
            publisher=row["publisher"] or "",
            pages=row["pages"] or 0,
            published_date=row["published_date"] or "",
            dimensions=row["dimensions"] or "",
            weight_grams=row["weight_grams"] or 0,
            book_format=row["book_format"] or "",
            is_featured=bool(row["is_featured"]),
            is_active=bool(row["is_active"]),
            category_name=row["category_name"] if "category_name" in row.keys() else "",
            created_at=row["created_at"],
        )

    def get_all_categories(self) -> List[Category]:
        with self._db.get_connection() as conn:
            rows = conn.execute(
                """
                SELECT c.*, COUNT(CASE WHEN p.is_active = 1 THEN 1 END) AS product_count
                FROM categories c
                LEFT JOIN products p ON p.category_id = c.id
                GROUP BY c.id
                ORDER BY c.id ASC
                """
            ).fetchall()
        return [
            Category(
                category_id=r["id"],
                name=r["name"],
                description=r["description"] or "",
                is_book_category=bool(r["is_book_category"]),
                product_count=r["product_count"],
            )
            for r in rows
        ]

    def create_category(self, name: str, description: str = "", is_book_category: bool = True) -> Category:
        cat = Category(None, name=name, description=description, is_book_category=is_book_category)
        with self._db.get_connection() as conn:
            existing = conn.execute(
                "SELECT id FROM categories WHERE LOWER(name) = LOWER(?)", (cat.name,)
            ).fetchone()
            if existing:
                raise ValueError(f"Kategori '{cat.name}' sudah ada.")
            cursor = conn.execute(
                "INSERT INTO categories (name, description, is_book_category) VALUES (?, ?, ?)",
                (cat.name, cat.description, int(cat.is_book_category)),
            )
            cat.id = cursor.lastrowid
        return cat

    def update_category(self, category_id: int, name: str, description: str, is_book_category: bool) -> Category:
        cat = Category(category_id, name=name, description=description, is_book_category=is_book_category)
        with self._db.get_connection() as conn:
            duplicate = conn.execute(
                "SELECT id FROM categories WHERE LOWER(name) = LOWER(?) AND id != ?",
                (cat.name, category_id),
            ).fetchone()
            if duplicate:
                raise ValueError(f"Nama kategori '{cat.name}' sudah digunakan.")
            conn.execute(
                "UPDATE categories SET name = ?, description = ?, is_book_category = ? WHERE id = ?",
                (cat.name, cat.description, int(cat.is_book_category), category_id),
            )
        return cat

    def delete_category(self, category_id: int) -> None:
        with self._db.get_connection() as conn:
            in_use = conn.execute(
                "SELECT COUNT(*) FROM products WHERE category_id = ? AND is_active = 1",
                (category_id,),
            ).fetchone()[0]
            if in_use > 0:
                raise ValueError("Kategori tidak dapat dihapus karena masih memiliki produk aktif.")
            conn.execute("DELETE FROM categories WHERE id = ?", (category_id,))

    def list_products(
        self,
        search_query: str = "",
        category_id: Optional[int] = None,
        min_price: Optional[int] = None,
        max_price: Optional[int] = None,
        sort_by: str = "terlaris",
        include_inactive: bool = False,
        only_discounted: bool = False,
        only_featured: bool = False,
    ) -> List[Product]:
        sql = """
            SELECT p.*, c.name AS category_name
            FROM products p
            JOIN categories c ON p.category_id = c.id
            WHERE 1=1
        """
        params: List[object] = []

        if not include_inactive:
            sql += " AND p.is_active = 1"

        if search_query.strip():
            kw = f"%{search_query.strip().lower()}%"
            sql += " AND (LOWER(p.name) LIKE ? OR LOWER(p.author_or_brand) LIKE ? OR LOWER(c.name) LIKE ? OR LOWER(p.isbn) LIKE ?)"
            params.extend([kw, kw, kw, kw])

        if category_id is not None and category_id > 0:
            sql += " AND p.category_id = ?"
            params.append(int(category_id))

        if min_price is not None and min_price >= 0:
            sql += " AND ROUND(p.price * (100 - p.discount_percent) / 100.0) >= ?"
            params.append(int(min_price))

        if max_price is not None and max_price > 0:
            sql += " AND ROUND(p.price * (100 - p.discount_percent) / 100.0) <= ?"
            params.append(int(max_price))

        if only_discounted:
            sql += " AND p.discount_percent > 0"

        if only_featured:
            sql += " AND p.is_featured = 1"

        order_clauses = {
            "terlaris": "p.sold_count DESC, p.rating DESC",
            "terbaru": "p.id DESC",
            "harga_terendah": "ROUND(p.price * (100 - p.discount_percent) / 100.0) ASC",
            "harga_tertinggi": "ROUND(p.price * (100 - p.discount_percent) / 100.0) DESC",
            "rating": "p.rating DESC, p.sold_count DESC",
        }
        sql += f" ORDER BY {order_clauses.get(sort_by, 'p.sold_count DESC, p.id DESC')}"

        with self._db.get_connection() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [self._row_to_product(r) for r in rows]

    def get_product_by_id(self, product_id: int) -> Optional[Product]:
        with self._db.get_connection() as conn:
            row = conn.execute(
                """
                SELECT p.*, c.name AS category_name
                FROM products p
                JOIN categories c ON p.category_id = c.id
                WHERE p.id = ?
                """,
                (product_id,),
            ).fetchone()
        return self._row_to_product(row) if row else None

    def create_product(
        self,
        name: str,
        category_id: int,
        author_or_brand: str,
        description: str,
        price: int,
        discount_percent: int = 0,
        stock: int = 0,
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
    ) -> Product:
        product = Product(
            product_id=None,
            name=name,
            category_id=category_id,
            author_or_brand=author_or_brand,
            description=description,
            price=price,
            discount_percent=discount_percent,
            stock=stock,
            image_path=image_path,
            is_book=is_book,
            isbn=isbn,
            publisher=publisher,
            pages=pages,
            published_date=published_date,
            dimensions=dimensions,
            weight_grams=weight_grams,
            book_format=book_format,
            is_featured=is_featured,
        )

        with self._db.get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO products (
                    name, category_id, author_or_brand, description, price,
                    discount_percent, stock, image_path, is_book, isbn,
                    publisher, pages, published_date, dimensions, weight_grams,
                    book_format, is_featured, is_active
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                """,
                (
                    product.name,
                    product.category_id,
                    product.author_or_brand,
                    product.description,
                    product.price,
                    product.discount_percent,
                    product.stock,
                    product.image_path,
                    int(product.is_book),
                    product.isbn,
                    product.publisher,
                    product.pages,
                    product.published_date,
                    product.dimensions,
                    product.weight_grams,
                    product.book_format,
                    int(product.is_featured),
                ),
            )
            new_id = cursor.lastrowid
        created = self.get_product_by_id(new_id)
        if not created:
            raise RuntimeError("Gagal mengambil data produk yang baru dibuat.")
        return created

    def update_product(
        self,
        product_id: int,
        name: str,
        category_id: int,
        author_or_brand: str,
        description: str,
        price: int,
        discount_percent: int,
        stock: int,
        image_path: str,
        is_book: bool = True,
        isbn: str = "",
        publisher: str = "",
        pages: int = 0,
        published_date: str = "",
        dimensions: str = "",
        weight_grams: int = 0,
        book_format: str = "",
        is_featured: bool = False,
    ) -> Product:
        validated = Product(
            product_id=product_id,
            name=name,
            category_id=category_id,
            author_or_brand=author_or_brand,
            description=description,
            price=price,
            discount_percent=discount_percent,
            stock=stock,
            image_path=image_path,
            is_book=is_book,
            isbn=isbn,
            publisher=publisher,
            pages=pages,
            published_date=published_date,
            dimensions=dimensions,
            weight_grams=weight_grams,
            book_format=book_format,
            is_featured=is_featured,
        )

        with self._db.get_connection() as conn:
            conn.execute(
                """
                UPDATE products
                SET name = ?, category_id = ?, author_or_brand = ?, description = ?,
                    price = ?, discount_percent = ?, stock = ?, image_path = ?,
                    is_book = ?, isbn = ?, publisher = ?, pages = ?,
                    published_date = ?, dimensions = ?, weight_grams = ?,
                    book_format = ?, is_featured = ?
                WHERE id = ?
                """,
                (
                    validated.name,
                    validated.category_id,
                    validated.author_or_brand,
                    validated.description,
                    validated.price,
                    validated.discount_percent,
                    validated.stock,
                    validated.image_path,
                    int(validated.is_book),
                    validated.isbn,
                    validated.publisher,
                    validated.pages,
                    validated.published_date,
                    validated.dimensions,
                    validated.weight_grams,
                    validated.book_format,
                    int(validated.is_featured),
                    product_id,
                ),
            )
        updated = self.get_product_by_id(product_id)
        if not updated:
            raise ValueError("Produk tidak ditemukan.")
        return updated

    def update_stock_and_pricing(
        self, product_id: int, stock: int, price: int, discount_percent: int
    ) -> Product:
        if int(price) <= 0:
            raise ValueError("Harga harus lebih dari Rp0.")
        if int(discount_percent) < 0 or int(discount_percent) > 90:
            raise ValueError("Diskon harus 0% - 90%.")
        if int(stock) < 0:
            raise ValueError("Stok tidak boleh negatif.")

        with self._db.get_connection() as conn:
            conn.execute(
                "UPDATE products SET stock = ?, price = ?, discount_percent = ? WHERE id = ?",
                (int(stock), int(price), int(discount_percent), product_id),
            )
        updated = self.get_product_by_id(product_id)
        if not updated:
            raise ValueError("Produk tidak ditemukan.")
        return updated

    def delete_product(self, product_id: int) -> None:
        """Menghapus produk secara aman tanpa merusak riwayat transaksi order_items."""
        with self._db.get_connection() as conn:
            has_orders = conn.execute(
                "SELECT COUNT(*) FROM order_items WHERE product_id = ?",
                (product_id,),
            ).fetchone()[0]
            # Hapus dari keranjang aktif pelanggan terlebih dahulu
            conn.execute("DELETE FROM cart_items WHERE product_id = ?", (product_id,))
            if has_orders > 0:
                # Soft-delete agar relasi histori transaksi dan laporan tetap utuh
                conn.execute("UPDATE products SET is_active = 0 WHERE id = ?", (product_id,))
            else:
                conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
