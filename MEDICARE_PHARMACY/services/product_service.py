from typing import List, Optional
from models import Category, Product
from .base_service import BaseService


class ProductService(BaseService):
    """Menangani CRUD kategori dan produk pada SQLite."""

    def list_categories(self) -> List[Category]:
        with self._db.get_connection() as conn:
            rows = conn.execute("SELECT * FROM categories ORDER BY id ASC").fetchall()
        return [
            Category(category_id=r["id"], name=r["name"], description=r["description"])
            for r in rows
        ]

    def create_category(self, name: str, description: str = "") -> Category:
        cleaned = name.strip()
        if len(cleaned) < 2:
            raise ValueError("Nama kategori minimal 2 karakter.")
        with self._db.get_connection() as conn:
            cur = conn.execute(
                "INSERT INTO categories (name, description) VALUES (?, ?)",
                (cleaned, description.strip()),
            )
            cat_id = int(cur.lastrowid)
        return Category(category_id=cat_id, name=cleaned, description=description)

    def delete_category(self, category_id: int) -> None:
        with self._db.get_connection() as conn:
            used = conn.execute(
                "SELECT COUNT(*) FROM products WHERE category_id = ?",
                (category_id,),
            ).fetchone()[0]
            if used > 0:
                raise ValueError("Kategori tidak dapat dihapus karena masih memiliki produk.")
            conn.execute("DELETE FROM categories WHERE id = ?", (category_id,))

    def list_products(
        self,
        search: str = "",
        category_id: Optional[int] = None,
        active_only: bool = True,
    ) -> List[Product]:
        query = """
            SELECT p.*, c.name AS category_name
            FROM products p
            JOIN categories c ON p.category_id = c.id
            WHERE 1=1
        """
        params: list = []
        if active_only:
            query += " AND p.status = 'active'"
        if category_id is not None:
            query += " AND p.category_id = ?"
            params.append(category_id)
        if search.strip():
            query += " AND LOWER(p.name) LIKE ?"
            params.append(f"%{search.strip().lower()}%")
        query += " ORDER BY p.id DESC"

        with self._db.get_connection() as conn:
            rows = conn.execute(query, params).fetchall()

        return [
            Product(
                product_id=r["id"],
                name=r["name"],
                category_id=r["category_id"],
                category_name=r["category_name"],
                description=r["description"],
                price=r["price"],
                discount_percent=r["discount_percent"],
                stock=r["stock"],
                min_stock=r["min_stock"],
                expiry_date=r["expiry_date"],
                image_path=r["image_path"],
                requires_staff_review=bool(r["requires_staff_review"]),
                status=r["status"],
            )
            for r in rows
        ]

    def get_product(self, product_id: int) -> Optional[Product]:
        with self._db.get_connection() as conn:
            r = conn.execute(
                """
                SELECT p.*, c.name AS category_name
                FROM products p
                JOIN categories c ON p.category_id = c.id
                WHERE p.id = ?
                """,
                (product_id,),
            ).fetchone()
        if not r:
            return None
        return Product(
            product_id=r["id"],
            name=r["name"],
            category_id=r["category_id"],
            category_name=r["category_name"],
            description=r["description"],
            price=r["price"],
            discount_percent=r["discount_percent"],
            stock=r["stock"],
            min_stock=r["min_stock"],
            expiry_date=r["expiry_date"],
            image_path=r["image_path"],
            requires_staff_review=bool(r["requires_staff_review"]),
            status=r["status"],
        )

    def create_product(
        self,
        name: str,
        category_id: int,
        description: str,
        price: float,
        discount_percent: float,
        stock: int,
        min_stock: int,
        expiry_date: str,
        image_path: str,
        requires_staff_review: bool = False,
    ) -> int:
        if len(name.strip()) < 2:
            raise ValueError("Nama produk minimal 2 karakter.")
        if price < 0 or stock < 0:
            raise ValueError("Harga dan stok tidak boleh negatif.")
        with self._db.get_connection() as conn:
            cur = conn.execute(
                """
                INSERT INTO products
                (name, category_id, description, price, discount_percent, stock, min_stock, expiry_date, image_path, requires_staff_review)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    name.strip(),
                    category_id,
                    description.strip(),
                    float(price),
                    float(discount_percent),
                    int(stock),
                    int(min_stock),
                    expiry_date.strip(),
                    image_path,
                    1 if requires_staff_review else 0,
                ),
            )
            return int(cur.lastrowid)

    def update_product(
        self,
        product_id: int,
        name: str,
        category_id: int,
        description: str,
        price: float,
        discount_percent: float,
        stock: int,
        min_stock: int,
        expiry_date: str,
        image_path: str,
        requires_staff_review: bool,
    ) -> None:
        with self._db.get_connection() as conn:
            conn.execute(
                """
                UPDATE products
                SET name=?, category_id=?, description=?, price=?, discount_percent=?,
                    stock=?, min_stock=?, expiry_date=?, image_path=?, requires_staff_review=?
                WHERE id=?
                """,
                (
                    name.strip(),
                    category_id,
                    description.strip(),
                    float(price),
                    float(discount_percent),
                    int(stock),
                    int(min_stock),
                    expiry_date.strip(),
                    image_path,
                    1 if requires_staff_review else 0,
                    product_id,
                ),
            )

    def delete_product(self, product_id: int) -> None:
        with self._db.get_connection() as conn:
            conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
