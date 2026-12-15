"""Definisi kriteria tetap. Tampilan aplikasi tidak dibentuk dari nama kolom dataset."""
from dataclasses import dataclass

@dataclass
class Criterion:
    key: str
    label: str
    weight: float
    kind: str  # 'benefit' atau 'cost'
    aliases: tuple[str, ...]
    numeric: bool = False

CRITERIA = [
    Criterion("umur", "Umur", 10.0, "benefit", ("umur", "usia", "age", "usia calon penerima"), True),
    Criterion("pekerjaan", "Pekerjaan", 12.0, "benefit", ("pekerjaan", "profesi", "job", "occupation", "mata pencaharian")),
    Criterion("status_perkawinan", "Status Perkawinan", 8.0, "benefit", ("status perkawinan", "status_pernikahan", "perkawinan", "marital status", "status kawin")),
    Criterion("pendapatan", "Pendapatan", 18.0, "cost", ("pendapatan", "penghasilan", "income", "penghasilan per bulan", "pendapatan bulanan"), True),
    Criterion("desil", "Desil", 12.0, "cost", ("desil", "desil kesejahteraan", "desil ekonomi", "tingkat desil"), True),
    Criterion("kondisi_rumah", "Kondisi Rumah", 12.0, "benefit", ("kondisi rumah", "keadaan rumah", "status rumah", "house condition")),
    Criterion("jumlah_tanggungan", "Jumlah Tanggungan", 10.0, "benefit", ("jumlah tanggungan", "tanggungan", "jumlah anggota ditanggung", "dependents", "beban keluarga"), True),
    Criterion("pendidikan", "Pendidikan", 6.0, "cost", ("pendidikan", "pendidikan terakhir", "tingkat pendidikan", "education")),
    Criterion("aset", "Aset", 7.0, "cost", ("aset", "kepemilikan aset", "jumlah aset", "asset")),
    Criterion("disabilitas", "Disabilitas", 5.0, "benefit", ("disabilitas", "difabel", "disabilitas anggota keluarga", "disability")),
]

OPTIONAL_ALIASES = {
    "id": ("id", "id warga", "nik", "nomor", "kode", "kode warga", "no"),
    "nama": ("nama", "nama warga", "nama calon penerima", "nama kepala keluarga", "name", "alternatif"),
}

DEFAULT_WEIGHTS = {c.key: c.weight for c in CRITERIA}
DEFAULT_TYPES = {c.key: c.kind for c in CRITERIA}
CRITERIA_BY_KEY = {c.key: c for c in CRITERIA}
