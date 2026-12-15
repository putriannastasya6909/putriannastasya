from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


class ExcelService:
    @staticmethod
    def export_sales(db, destination: str | Path) -> Path:
        wb = Workbook()
        ws = wb.active
        ws.title = "Transaksi"
        headers = ["No. Transaksi", "Tanggal", "Kasir", "Jumlah Barang", "Subtotal", "Diskon", "Total", "Dibayar", "Kembalian"]
        ws.append(headers)
        sales = db.list_sales(limit=100000)
        for s in sales:
            ws.append([s["invoice_no"], s["sale_date"], s["cashier_name"], s["item_count"], s["subtotal"], s["discount"], s["total"], s["paid"], s["change_amount"]])
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="17324D")
            cell.alignment = Alignment(horizontal="center")
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for col in ws.columns:
            max_len = min(max(len(str(c.value or "")) for c in col) + 2, 32)
            ws.column_dimensions[get_column_letter(col[0].column)].width = max_len

        detail = wb.create_sheet("Detail Barang")
        detail.append(["No. Transaksi", "Tanggal", "SKU", "Nama Produk", "Qty", "Harga Satuan", "Subtotal"])
        for sale in sales:
            full = db.get_sale(sale["id"])
            for item in (full or {}).get("items", []):
                detail.append([sale["invoice_no"], sale["sale_date"], item["sku"], item["product_name"], item["qty"], item["unit_price"], item["line_total"]])
        for cell in detail[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="0F766E")
        detail.freeze_panes = "A2"
        detail.auto_filter.ref = detail.dimensions
        for col in detail.columns:
            max_len = min(max(len(str(c.value or "")) for c in col) + 2, 35)
            detail.column_dimensions[get_column_letter(col[0].column)].width = max_len

        products = wb.create_sheet("Daftar Produk")
        products.append(["SKU", "Barcode", "Nama Produk", "Kategori", "Satuan", "Harga", "Stok", "Status"])
        for product in db.list_products(include_inactive=True):
            products.append([product["sku"], product["barcode"], product["name"], product["category"],
                             product["unit"], product["price"], product["stock"],
                             "Aktif" if product["active"] else "Nonaktif"])
        for cell in products[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="334155")
        products.freeze_panes = "A2"
        products.auto_filter.ref = products.dimensions
        for col in products.columns:
            max_len = min(max(len(str(c.value or "")) for c in col) + 2, 35)
            products.column_dimensions[get_column_letter(col[0].column)].width = max_len

        dest = Path(destination)
        dest.parent.mkdir(parents=True, exist_ok=True)
        wb.save(dest)
        return dest
