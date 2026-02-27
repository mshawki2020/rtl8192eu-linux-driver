from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import json
from typing import Dict, List, Optional


DEFAULT_DIR = Path.home() / ".barcode_compare_ai"
DEFAULT_PATH = DEFAULT_DIR / "profile.json"


@dataclass
class LearningProfile:
    aliases: Dict[str, int] = field(default_factory=dict)
    source_preferences: Dict[str, Dict[str, str]] = field(default_factory=dict)

    @classmethod
    def load_default(cls) -> "LearningProfile":
        if not DEFAULT_PATH.exists():
            return cls()
        try:
            data = json.loads(DEFAULT_PATH.read_text(encoding="utf-8"))
            return cls(
                aliases=dict(data.get("aliases", {})),
                source_preferences=dict(data.get("source_preferences", {})),
            )
        except Exception:
            return cls()

    def save_default(self) -> None:
        DEFAULT_DIR.mkdir(parents=True, exist_ok=True)
        payload = {
            "aliases": self.aliases,
            "source_preferences": self.source_preferences,
        }
        DEFAULT_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def alias_bonus(self, column_name: str) -> float:
        key = self._normalize_key(column_name)
        count = self.aliases.get(key, 0)
        return min(0.2, count * 0.02)

    def get_preferred_column(self, source_label: str, current_columns: List[str]) -> Optional[str]:
        normalized = {self._normalize_key(c): c for c in current_columns}
        saved = self.source_preferences.get(source_label, {})
        for _, column_key in saved.items():
            if column_key in normalized:
                return normalized[column_key]
        return None

    def remember_column(self, source_label: str, selected_column: str, current_columns: List[str]) -> None:
        col_key = self._normalize_key(selected_column)
        self.aliases[col_key] = self.aliases.get(col_key, 0) + 1

        signature = self._dataset_signature(current_columns)
        per_source = self.source_preferences.setdefault(source_label, {})
        per_source[signature] = col_key

    @staticmethod
    def _dataset_signature(columns: List[str]) -> str:
        return "|".join(sorted(LearningProfile._normalize_key(c) for c in columns))[:300]

    @staticmethod
    def _normalize_key(value: str) -> str:
        return "".join(ch.lower() for ch in str(value).strip() if ch.isalnum())
