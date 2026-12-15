from __future__ import annotations
import re
import unicodedata
from typing import Dict, Iterable
import pandas as pd
import numpy as np
from models.criteria import CRITERIA, OPTIONAL_ALIASES


def normalize_header(value: object) -> str:
    text = unicodedata.normalize("NFKD", str(value)).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def suggest_column_mapping(columns: Iterable[object]) -> dict[str, str | None]:
    """Tebak kolom dari alias. Pengguna tetap dapat mengubah hasilnya."""
    cols = [str(c) for c in columns]
    normalized = {normalize_header(c): c for c in cols}
    mapping: dict[str, str | None] = {}
    all_aliases = {c.key: c.aliases for c in CRITERIA}
    all_aliases.update(OPTIONAL_ALIASES)
    for key, aliases in all_aliases.items():
        match = None
        for alias in aliases:
            n = normalize_header(alias)
            if n in normalized:
                match = normalized[n]
                break
        if match is None:
            for alias in aliases:
                n = normalize_header(alias)
                candidates = [col for col in cols if n and n in normalize_header(col)]
                if len(candidates) == 1:
                    match = candidates[0]
                    break
        mapping[key] = match
    return mapping


def build_canonical_dataframe(source: pd.DataFrame, mapping: Dict[str, str | None]) -> pd.DataFrame:
    """Bentuk data internal yang stabil, terlepas dari header file sumber."""
    missing = [c.label for c in CRITERIA if not mapping.get(c.key)]
    if missing:
        raise ValueError("Kolom kriteria belum dipetakan: " + ", ".join(missing))

    result = pd.DataFrame(index=source.index)
    id_col = mapping.get("id")
    name_col = mapping.get("nama")
    result["id"] = source[id_col].astype(str) if id_col else [f"ALT-{i:04d}" for i in range(1, len(source) + 1)]
    result["nama"] = source[name_col].astype(str) if name_col else [f"Alternatif {i:04d}" for i in range(1, len(source) + 1)]
    for c in CRITERIA:
        result[c.key] = source[mapping[c.key]]
    result.reset_index(drop=True, inplace=True)
    return result


def missing_value_report(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for c in CRITERIA:
        if c.key in df.columns:
            count = int(df[c.key].isna().sum() + df[c.key].astype(str).str.strip().eq("").sum())
            rows.append({"Kriteria": c.label, "Nilai kosong": count, "Total data": len(df)})
    return pd.DataFrame(rows)


def numeric_series(series: pd.Series) -> pd.Series:
    """Konversi angka, termasuk format rupiah sederhana, menjadi numerik."""
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    cleaned = series.astype(str).str.strip()
    cleaned = cleaned.str.replace(r"(?i)rp\s*", "", regex=True)
    cleaned = cleaned.str.replace(r"[.\s]", "", regex=True)
    cleaned = cleaned.str.replace(",", ".", regex=False)
    cleaned = cleaned.replace({"": np.nan, "nan": np.nan, "None": np.nan, "-": np.nan})
    return pd.to_numeric(cleaned, errors="coerce")
