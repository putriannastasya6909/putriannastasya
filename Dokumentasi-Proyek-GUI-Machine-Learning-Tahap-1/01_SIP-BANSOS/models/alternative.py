"""Nama model sederhana untuk merepresentasikan alternatif calon penerima."""
from dataclasses import dataclass

@dataclass
class Alternative:
    id: str
    nama: str
    values: dict
