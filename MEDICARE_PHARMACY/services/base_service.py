from abc import ABC
from database import DatabaseManager


class BaseService(ABC):
    """Base service class yang mengekapsulasi akses ke DatabaseManager."""

    def __init__(self, db_manager: DatabaseManager) -> None:
        self._db = db_manager
