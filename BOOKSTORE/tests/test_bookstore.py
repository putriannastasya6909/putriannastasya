from __future__ import annotations

import os
import sys
import tempfile
import unittest

BOOKSTORE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BOOKSTORE_DIR not in sys.path:
    sys.path.insert(0, BOOKSTORE_DIR)

from database.database_manager import DatabaseManager
from models.user import Admin, Customer
from services.auth_service import AuthService
from services.cart_service import CartService
from services.order_service import OrderService
from services.product_service import ProductService


class BookstoreSystemTest(unittest.TestCase):
    """Pengujian terpadu fungsi OOP, SQLite, autentikasi, katalog, keranjang, dan checkout."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self._tmp.name, "test_bookstore.db")
        self.db = DatabaseManager(self.db_path)
        self.auth = AuthService(self.db)
        self.products = ProductService(self.db)
        self.cart = CartService(self.db, self.products)
        self.orders = OrderService(self.db, self.cart)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_01_admin_and_customer_login_polymorphism(self) -> None:
        admin = self.auth.login("admin@bookstore.id", "admin123")
        self.assertIsInstance(admin, Admin)
        self.assertTrue(admin.can_manage_store())
        self.assertIn("manage_products", admin.get_role_permissions())

        cust = self.auth.login("budi@pelanggan.id", "pelanggan123")
        self.assertIsInstance(cust, Customer)
        self.assertFalse(cust.can_manage_store())
        self.assertIn("checkout", cust.get_role_permissions())

        with self.assertRaises(ValueError):
            self.auth.login("admin@bookstore.id", "salahpassword")

    def test_02_customer_registration_and_duplicate_check(self) -> None:
        new_user = self.auth.register_customer(
            full_name="Dewi Lestari",
            email="dewi@contoh.id",
            password="rahasia123",
            confirm_password="rahasia123",
            phone="08123456789",
            address="Jl. Sudirman No. 12, Yogyakarta",
        )
        self.assertIsNotNone(new_user.id)
        self.assertEqual(new_user.role, "customer")

        with self.assertRaises(ValueError):
            self.auth.register_customer(
                full_name="Duplikat",
                email="dewi@contoh.id",
                password="rahasia123",
                confirm_password="rahasia123",
            )

    def test_03_product_crud_search_and_filter(self) -> None:
        cats = self.products.get_all_categories()
        self.assertGreaterEqual(len(cats), 9)
        initial_list = self.products.list_products()
        self.assertGreaterEqual(len(initial_list), 16)

        created = self.products.create_product(
            name="Desain Arsitektur Perangkat Lunak",
            category_id=cats[3].id,
            author_or_brand="Dr. Andi Wijaya",
            description="Buku referensi pola arsitektur aplikasi desktop.",
            price=150000,
            discount_percent=10,
            stock=8,
            image_path="assets/products/prod_05_oop_python.jpg",
            is_book=True,
            isbn="978-623-111-222-3",
            publisher="Informatika",
            pages=320,
        )
        self.assertEqual(created.discounted_price, 135000)

        found = self.products.list_products(search_query="Arsitektur Perangkat Lunak")
        self.assertEqual(len(found), 1)

        updated = self.products.update_product(
            product_id=created.id,
            name="Desain Arsitektur Perangkat Lunak Edisi 2",
            category_id=cats[3].id,
            author_or_brand="Dr. Andi Wijaya",
            description="Edisi revisi.",
            price=160000,
            discount_percent=0,
            stock=12,
            image_path="assets/products/prod_05_oop_python.jpg",
        )
        self.assertEqual(updated.stock, 12)
        self.assertEqual(updated.discounted_price, 160000)

        self.products.delete_product(created.id)
        self.assertIsNone(self.products.get_product_by_id(created.id))

    def test_04_cart_stock_validation_checkout_and_safe_delete(self) -> None:
        cust = self.auth.login("budi@pelanggan.id", "pelanggan123")
        all_products = self.products.list_products()
        target = all_products[0]
        initial_stock = target.stock

        # Validasi tidak dapat melebihi stok
        with self.assertRaises(ValueError):
            self.cart.add_to_cart(cust.id, target.id, initial_stock + 5)

        cart = self.cart.add_to_cart(cust.id, target.id, 2)
        self.assertEqual(cart.total_items, 2)

        cart = self.cart.update_quantity(cust.id, target.id, 3)
        self.assertEqual(cart.total_items, 3)

        order = self.orders.checkout(
            user_id=cust.id,
            customer_name=cust.full_name,
            shipping_address=cust.address,
            shipping_method_code="delivery",
            payment_method="QRIS Simulasi",
        )
        self.assertTrue(order.order_code.startswith("ORD-"))
        self.assertEqual(order.status, "Diproses")

        # Keranjang kosong setelah checkout dan stok berkurang tepat 3
        self.assertTrue(self.cart.get_cart(cust.id).is_empty)
        refreshed_prod = self.products.get_product_by_id(target.id)
        self.assertEqual(refreshed_prod.stock, initial_stock - 3)

        # Admin memperbarui status pesanan
        updated_order = self.orders.update_order_status(order.id, "Selesai")
        self.assertEqual(updated_order.status, "Selesai")

        # Hapus produk yang sudah ada di transaksi -> soft-delete, histori transaksi tetap utuh
        self.products.delete_product(target.id)
        hist = self.orders.get_order_by_id(order.id)
        self.assertIsNotNone(hist)
        self.assertEqual(len(hist.items), 1)
        self.assertEqual(hist.items[0].product_name, target.name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
