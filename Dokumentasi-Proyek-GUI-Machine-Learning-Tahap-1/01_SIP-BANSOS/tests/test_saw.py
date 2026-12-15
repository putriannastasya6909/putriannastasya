import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
from models.criteria import CRITERIA, DEFAULT_TYPES, DEFAULT_WEIGHTS
from services.rubrics import DEFAULT_CATEGORY_SCORES
from services.saw import run_saw
from services.preprocessing import build_canonical_dataframe


def test_dummy_dataset_runs_saw():
    root = Path(__file__).resolve().parents[1]
    source = pd.read_csv(root / "data" / "contoh_calon_penerima.csv")
    mapping = {
        "id": "Kode Warga", "nama": "Nama Warga", "umur": "Usia",
        "pekerjaan": "Mata Pencaharian", "status_perkawinan": "Status Kawin",
        "pendapatan": "Penghasilan Bulanan", "desil": "Desil Kesejahteraan",
        "kondisi_rumah": "Keadaan Rumah", "jumlah_tanggungan": "Beban Keluarga",
        "pendidikan": "Pendidikan Terakhir", "aset": "Kepemilikan Aset", "disabilitas": "Difabel",
    }
    canonical = build_canonical_dataframe(source, mapping)
    result, matrix = run_saw(canonical, DEFAULT_WEIGHTS, DEFAULT_TYPES, DEFAULT_CATEGORY_SCORES)
    assert len(result) == len(source)
    assert result["peringkat"].min() == 1
    assert result["nilai_akhir"].between(0, 1).all()
    assert len(matrix.columns) == len(CRITERIA)
    assert matrix.isna().sum().sum() == 0


def test_alternate_headers_are_mapped_without_changing_internal_schema():
    from services.preprocessing import suggest_column_mapping
    root = Path(__file__).resolve().parents[1]
    source = pd.read_csv(root / "data" / "contoh_calon_penerima.csv")
    mapping = suggest_column_mapping(source.columns)
    canonical = build_canonical_dataframe(source, mapping)
    expected = ["id", "nama"] + [c.key for c in CRITERIA]
    assert list(canonical.columns) == expected
    assert len(canonical) == len(source)


if __name__ == "__main__":
    test_dummy_dataset_runs_saw()
    test_alternate_headers_are_mapped_without_changing_internal_schema()
    print("OK: SAW dan pemetaan kolom berhasil diuji.")
