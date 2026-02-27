from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Iterable, Optional

import pandas as pd

from learning import LearningProfile

BARCODE_HINTS = (
    "barcode",
    "bar code",
    "ean",
    "upc",
    "gtin",
    "codice",
    "code",
    "articolo",
    "item code",
    "material",
)


@dataclass
class DetectionResult:
    column: Optional[str]
    confidence: float
    reason: str


@dataclass
class ComparisonResult:
    existing_rows: pd.DataFrame
    missing_rows: pd.DataFrame
    sap_barcode_column: str
    reference_barcode_column: str


class BarcodeComparator:
    def __init__(self, profile: Optional[LearningProfile] = None) -> None:
        self.profile = profile or LearningProfile.load_default()

    @staticmethod
    def load_excel(file_path: str | Path) -> pd.DataFrame:
        path = Path(file_path)
        if path.suffix.lower() not in {".xlsx", ".xls", ".xlsm"}:
            raise ValueError(f"Unsupported file type: {path.suffix}")
        df = pd.read_excel(path)
        if df.empty:
            raise ValueError(f"Excel file '{path.name}' has no rows")
        return df

    def detect_barcode_column(self, df: pd.DataFrame, source_label: str) -> DetectionResult:
        columns = list(df.columns)
        if not columns:
            return DetectionResult(None, 0.0, "no columns found")

        preferred = self.profile.get_preferred_column(source_label, columns)
        if preferred:
            return DetectionResult(preferred, 0.95, "learned from previous selections")

        scored: list[tuple[str, float, str]] = []
        for col in columns:
            score, reason = self._score_column(df[col], str(col))
            scored.append((str(col), score, reason))

        scored.sort(key=lambda item: item[1], reverse=True)
        best_col, best_score, reason = scored[0]
        if best_score < 0.2:
            return DetectionResult(None, best_score, f"low confidence: {reason}")
        return DetectionResult(best_col, best_score, reason)

    def compare(
        self,
        reference_df: pd.DataFrame,
        sap_df: pd.DataFrame,
        reference_col: str,
        sap_col: str,
    ) -> ComparisonResult:
        reference = reference_df.copy()
        sap = sap_df.copy()

        reference["_normalized_barcode"] = reference[reference_col].map(normalize_barcode)
        sap["_normalized_barcode"] = sap[sap_col].map(normalize_barcode)

        reference = reference[reference["_normalized_barcode"].notna()]
        sap = sap[sap["_normalized_barcode"].notna()]

        ref_set = set(reference["_normalized_barcode"].astype(str).tolist())
        exists_mask = sap["_normalized_barcode"].astype(str).isin(ref_set)

        existing_rows = sap[exists_mask].drop(columns=["_normalized_barcode"])
        missing_rows = sap[~exists_mask].drop(columns=["_normalized_barcode"])

        return ComparisonResult(
            existing_rows=existing_rows,
            missing_rows=missing_rows,
            sap_barcode_column=sap_col,
            reference_barcode_column=reference_col,
        )

    @staticmethod
    def export_result(result: ComparisonResult, output_path: str | Path) -> None:
        output = Path(output_path)
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            result.existing_rows.to_excel(writer, sheet_name="existing_barcodes", index=False)
            result.missing_rows.to_excel(writer, sheet_name="missing_barcodes", index=False)

    def remember_selection(self, source_label: str, selected_column: str, df: pd.DataFrame) -> None:
        self.profile.remember_column(source_label, selected_column, list(map(str, df.columns)))
        self.profile.save_default()

    def _score_column(self, series: pd.Series, name: str) -> tuple[float, str]:
        lowered = name.strip().lower()
        score = 0.0
        reasons: list[str] = []

        if any(h in lowered for h in BARCODE_HINTS):
            score += 0.65
            reasons.append("name resembles barcode field")

        cleaned_values = [normalize_barcode(v) for v in series.head(200).tolist()]
        non_null = [v for v in cleaned_values if v]
        if non_null:
            avg_len = sum(len(v) for v in non_null) / len(non_null)
            digit_ratio = sum(ch.isdigit() for v in non_null for ch in v) / max(
                1, sum(len(v) for v in non_null)
            )
            uniqueness = len(set(non_null)) / len(non_null)

            if 8 <= avg_len <= 14:
                score += 0.15
                reasons.append("length close to common barcode standards")
            if digit_ratio > 0.7:
                score += 0.1
                reasons.append("mostly numeric values")
            if uniqueness > 0.8:
                score += 0.1
                reasons.append("values are highly unique")

        learned_bonus = self.profile.alias_bonus(name)
        if learned_bonus:
            score += learned_bonus
            reasons.append("boosted by learned alias history")

        reason = ", ".join(reasons) if reasons else "no strong barcode patterns"
        return min(score, 0.99), reason


def normalize_barcode(value: object) -> Optional[str]:
    if value is None:
        return None
    text = str(value).strip()
    if not text or text.lower() in {"nan", "none"}:
        return None

    text = re.sub(r"\.0$", "", text)
    text = re.sub(r"[^0-9A-Za-z]", "", text)
    if not text:
        return None
    return text.upper()
