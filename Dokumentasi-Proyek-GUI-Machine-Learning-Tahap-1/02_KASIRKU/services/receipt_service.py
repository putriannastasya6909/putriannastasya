from datetime import datetime
from pathlib import Path


def rupiah(value: int | float) -> str:
    return f"Rp{int(value):,}".replace(",", ".")


class ReceiptService:
    @staticmethod
    def build_text(sale: dict, store_name: str, business_type: str = "UMKM") -> str:
        width = 40
        lines = [
            store_name.strip() or "TOKO ANDA",
            "=" * width,
            f"No. Transaksi : {sale.get('invoice_no', '-')}",
            f"Tanggal       : {sale.get('sale_date', datetime.now().isoformat())[:19].replace('T', ' ')}",
            f"Kasir         : {sale.get('cashier_name', '-')}",
            "-" * width,
        ]
        for item in sale.get("items", []):
            name = str(item.get("name", item.get("product_name", "Produk")))[:width]
            qty = int(item.get("qty", 0))
            unit_price = int(item.get("unit_price", 0))
            line_total = int(item.get("line_total", qty * unit_price))
            lines.append(name)
            lines.append(f"  {qty} x {rupiah(unit_price):>12}  {rupiah(line_total):>12}")
        lines += [
            "-" * width,
            f"Jumlah barang : {int(sale.get('item_count', sum(int(x.get('qty',0)) for x in sale.get('items',[]))))}",
            f"Subtotal      : {rupiah(sale.get('subtotal', 0))}",
            f"Diskon        : {rupiah(sale.get('discount', 0))}",
            "=" * width,
            f"TOTAL         : {rupiah(sale.get('total', 0))}",
            f"Uang dibayar  : {rupiah(sale.get('paid', 0))}",
            f"Kembalian     : {rupiah(sale.get('change_amount', 0))}",
            "=" * width,
            "Terima kasih telah berbelanja!",
            "Simpan struk ini sebagai bukti transaksi.",
            "",
        ]
        return "\n".join(lines)

    @staticmethod
    def save(text: str, invoice_no: str, receipts_dir: str | Path) -> Path:
        folder = Path(receipts_dir)
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{invoice_no}.txt"
        path.write_text(text, encoding="utf-8")
        return path
