import tempfile
import unittest
from pathlib import Path

from database import DatabaseManager
from services.cashier_service import CashierService


class CashierLogicTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = DatabaseManager(Path(self.temp.name))
        self.user = self.db.authenticate("admin", "admin123")
        self.service = CashierService(self.db)

    def tearDown(self):
        self.temp.cleanup()

    def test_add_product_and_total(self):
        product = self.db.list_products()[0]
        self.service.add_product(product, 2)
        self.assertEqual(self.service.subtotal, product["price"] * 2)
        self.assertEqual(self.service.total(1000), product["price"] * 2 - 1000)

    def test_checkout_records_sale_and_reduces_stock(self):
        product = self.db.list_products()[0]
        original_stock = product["stock"]
        self.service.add_product(product, 2)
        sale = self.db.checkout(self.service.items, self.user, 1000, product["price"] * 2)
        self.assertEqual(sale["total"], product["price"] * 2 - 1000)
        self.assertEqual(sale["change_amount"], 1000)
        updated = self.db.get_product(product["id"])
        self.assertEqual(updated["stock"], original_stock - 2)
        stored = self.db.get_sale(sale["id"])
        self.assertEqual(len(stored["items"]), 1)

    def test_checkout_rejects_insufficient_payment(self):
        product = self.db.list_products()[0]
        self.service.add_product(product, 1)
        with self.assertRaises(ValueError):
            self.db.checkout(self.service.items, self.user, 0, 1)

    def test_barcode_normalization(self):
        from services.barcode_service import BarcodeService
        self.assertEqual(BarcodeService.normalize("brg001"), "BRG001")
        with self.assertRaises(ValueError):
            BarcodeService.normalize("KODE/ANEH?")

    def test_receipt_and_excel_export(self):
        from services.receipt_service import ReceiptService
        from services.excel_service import ExcelService
        from openpyxl import load_workbook
        product = self.db.list_products()[0]
        sale = self.db.checkout([{"product_id": product["id"], "qty": 1}], self.user, 500, product["price"])
        receipt = ReceiptService.build_text(sale, "Toko Uji", "UMKM")
        for label in ("Subtotal", "Diskon", "TOTAL", "Uang dibayar", "Kembalian"):
            self.assertIn(label, receipt)
        path = ExcelService.export_sales(self.db, Path(self.temp.name) / "laporan.xlsx")
        workbook = load_workbook(path, read_only=True)
        self.assertIn("Transaksi", workbook.sheetnames)
        self.assertIn("Detail Barang", workbook.sheetnames)
        self.assertIn("Daftar Produk", workbook.sheetnames)
        workbook.close()


if __name__ == "__main__":
    unittest.main()
