from dataclasses import dataclass
from typing import Optional

@dataclass
class UMKM:
    id: Optional[int]
    name: str
    category_id: int
    description: str
    address: str
    village: str
    district: str
    city: str
    latitude: float
    longitude: float
    phone: str = ""
    opening_hours: str = ""
    price_range: str = ""
    image_path: str = ""
    is_active: bool = True

@dataclass
class Category:
    id: Optional[int]
    name: str
    description: str = ""
    color: str = "#2D8C75"

@dataclass
class User:
    id: int
    username: str
    full_name: str
    role: str = "admin"
