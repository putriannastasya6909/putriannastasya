from __future__ import annotations
import pandas as pd
import numpy as np
from models.criteria import CRITERIA
from services.preprocessing import numeric_series


def transform_to_scores(df: pd.DataFrame, category_scores: dict[str, dict[str, float]]) -> pd.DataFrame:
    """Ubah nilai input menjadi matriks numerik sesuai rubrik kategori.

    Kategori yang belum dipetakan menjadi NaN dan tidak ditebak otomatis.
    """
    scored = pd.DataFrame(index=df.index)
    for criterion in CRITERIA:
        values = df[criterion.key]
        if criterion.numeric:
            scored[criterion.key] = numeric_series(values)
            continue
        mapping = category_scores.get(criterion.key, {})
        # Pencocokan kategori tidak peka huruf besar/kecil dan spasi tepi.
        lookup = {str(k).strip().casefold(): float(v) for k, v in mapping.items()}
        def convert(value):
            if pd.isna(value) or str(value).strip() == "":
                return np.nan
            text = str(value).strip()
            try:
                return float(text.replace(",", "."))
            except ValueError:
                return lookup.get(text.casefold(), np.nan)
        scored[criterion.key] = values.map(convert)
    return scored


def run_saw(
    alternatives: pd.DataFrame,
    weights: dict[str, float],
    types: dict[str, str],
    category_scores: dict[str, dict[str, float]],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Jalankan SAW. Mengembalikan hasil ranking dan matriks skor numerik."""
    if alternatives.empty:
        raise ValueError("Belum ada data alternatif untuk dihitung.")
    score_matrix = transform_to_scores(alternatives, category_scores)
    keys = [c.key for c in CRITERIA]
    complete_mask = score_matrix[keys].notna().all(axis=1)
    usable = score_matrix.loc[complete_mask].copy()
    if usable.empty:
        raise ValueError("Tidak ada baris lengkap. Periksa nilai kosong dan pemetaan skor kategori.")

    weight_values = {k: float(weights.get(k, 0)) for k in keys}
    if any(v < 0 for v in weight_values.values()):
        raise ValueError("Bobot tidak boleh negatif.")
    total = sum(weight_values.values())
    if total <= 0:
        raise ValueError("Total bobot harus lebih besar dari nol.")
    normalized_weights = {k: v / total for k, v in weight_values.items()}

    normalized = pd.DataFrame(index=usable.index)
    for key in keys:
        series = usable[key].astype(float)
        kind = types.get(key, "benefit")
        if kind == "benefit":
            max_value = series.max()
            normalized[key] = (series / max_value) if max_value != 0 else 0.0
        elif kind == "cost":
            min_value = series.min()
            # Nilai biaya nol mendapat nilai preferensi tertinggi; hindari pembagian nol.
            if (series == 0).any():
                positive = series[series > 0]
                smallest_positive = positive.min() if not positive.empty else 0.0
                normalized[key] = series.apply(lambda x: 1.0 if x == 0 else (smallest_positive / x if smallest_positive > 0 else 0.0))
            else:
                normalized[key] = min_value / series
        else:
            raise ValueError(f"Tipe kriteria '{kind}' untuk {key} tidak dikenal.")

    weighted = normalized.copy()
    for key in keys:
        weighted[key] = weighted[key] * normalized_weights[key]
    totals = weighted.sum(axis=1)

    result = alternatives.loc[usable.index, ["id", "nama"]].copy()
    result["nilai_akhir"] = totals
    result["peringkat"] = result["nilai_akhir"].rank(method="min", ascending=False).astype(int)
    result = result.sort_values(["peringkat", "id"]).reset_index(drop=True)
    result["status"] = "Prioritas untuk diverifikasi"
    return result, score_matrix


def category_values(df: pd.DataFrame, key: str) -> list[str]:
    values = df[key].dropna().astype(str).str.strip()
    values = values[values.ne("")]
    return sorted(values.unique().tolist(), key=str.casefold)
