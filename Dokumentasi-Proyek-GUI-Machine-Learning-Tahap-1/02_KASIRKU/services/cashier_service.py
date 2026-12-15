class CashierService:
    """Aturan keranjang belanja; penyimpanan transaksi tetap ditangani DatabaseManager."""
    def __init__(self, db):
        self.db = db
        self.items: list[dict] = []

    def clear(self):
        self.items.clear()

    def add_product(self, product: dict, qty: int = 1):
        qty = int(qty)
        if qty <= 0:
            raise ValueError("Jumlah harus lebih dari nol.")
        existing = next((x for x in self.items if x["product_id"] == product["id"]), None)
        current_qty = existing["qty"] if existing else 0
        if current_qty + qty > int(product["stock"]):
            raise ValueError(f"Stok {product['name']} tidak mencukupi. Stok tersedia: {product['stock']}.")
        if existing:
            existing["qty"] += qty
        else:
            self.items.append({
                "product_id": product["id"], "sku": product["sku"], "barcode": product["barcode"],
                "name": product["name"], "qty": qty, "unit_price": int(product["price"]),
                "stock": int(product["stock"]),
            })

    def remove_product(self, product_id: int):
        self.items = [x for x in self.items if x["product_id"] != product_id]

    def set_quantity(self, product_id: int, qty: int):
        qty = int(qty)
        item = next((x for x in self.items if x["product_id"] == product_id), None)
        if not item:
            return
        if qty <= 0:
            self.remove_product(product_id)
            return
        if qty > item["stock"]:
            raise ValueError(f"Stok hanya tersedia {item['stock']}.")
        item["qty"] = qty

    @property
    def subtotal(self) -> int:
        return sum(x["qty"] * x["unit_price"] for x in self.items)

    def total(self, discount: int = 0) -> int:
        discount = max(0, min(int(discount), self.subtotal))
        return self.subtotal - discount
