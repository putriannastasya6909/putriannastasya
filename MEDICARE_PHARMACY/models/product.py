class Category:
    """Entitas kategori produk apotek."""

    def __init__(self, category_id: int, name: str, description: str = "") -> None:
        self._id = category_id
        self._name = name.strip()
        self._description = description.strip()

    @property
    def id(self) -> int:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        if len(value.strip()) < 2:
            raise ValueError("Nama kategori minimal 2 karakter.")
        self._name = value.strip()

    @property
    def description(self) -> str:
        return self._description


class Product:
    """Entitas produk apotek dengan enkapsulasi harga, diskon, dan validasi stok."""

    def __init__(
        self,
        product_id: int,
        name: str,
        category_id: int,
        category_name: str,
        description: str,
        price: float,
        discount_percent: float,
        stock: int,
        min_stock: int,
        expiry_date: str,
        image_path: str,
        requires_staff_review: bool = False,
        status: str = "active",
    ) -> None:
        self._id = product_id
        self._name = name.strip()
        self._category_id = category_id
        self._category_name = category_name
        self._description = description.strip()
        self._price = max(0.0, float(price))
        self._discount_percent = max(0.0, min(95.0, float(discount_percent)))
        self._stock = max(0, int(stock))
        self._min_stock = max(0, int(min_stock))
        self._expiry_date = expiry_date.strip()
        self._image_path = image_path
        self._requires_staff_review = bool(requires_staff_review)
        self._status = status

    @property
    def id(self) -> int:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @property
    def category_id(self) -> int:
        return self._category_id

    @property
    def category_name(self) -> str:
        return self._category_name

    @property
    def description(self) -> str:
        return self._description

    @property
    def price(self) -> float:
        return self._price

    @property
    def discount_percent(self) -> float:
        return self._discount_percent

    @property
    def stock(self) -> int:
        return self._stock

    @stock.setter
    def stock(self, value: int) -> None:
        if value < 0:
            raise ValueError("Stok produk tidak boleh bernilai negatif.")
        self._stock = int(value)

    @property
    def min_stock(self) -> int:
        return self._min_stock

    @property
    def expiry_date(self) -> str:
        return self._expiry_date

    @property
    def image_path(self) -> str:
        return self._image_path

    @property
    def requires_staff_review(self) -> bool:
        return self._requires_staff_review

    @property
    def status(self) -> str:
        return self._status

    def get_final_price(self) -> float:
        return round(self._price * (1.0 - self._discount_percent / 100.0))

    def is_low_stock(self) -> bool:
        return 0 < self._stock <= self._min_stock

    def is_out_of_stock(self) -> bool:
        return self._stock <= 0
