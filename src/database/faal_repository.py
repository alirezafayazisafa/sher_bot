"""Repository for Hafez fortune entries stored in a MySQL dump."""
from __future__ import annotations

import random
import re
from pathlib import Path
from typing import Optional

from ..database.models import Faal
from ..utils.logger import Logger


class FaalRepository:
    """Loads faal rows from the bundled SQL dump without requiring MySQL."""

    _ROW_PATTERN = re.compile(
        r"\((\d+),\s*'((?:[^']|\\')*)',\s*'((?:[^']|\\')*)'\)",
        flags=re.DOTALL,
    )

    def __init__(self, sql_path: str):
        self.logger = Logger()
        self._sql_path = sql_path
        self._faals: list[Faal] = []
        self._load_data()

    def _load_data(self) -> None:
        path = Path(self._sql_path)
        if not path.exists():
            raise FileNotFoundError(f"فایل فال حافظ یافت نشد: {self._sql_path}")

        content = path.read_text(encoding="utf-8", errors="replace")
        self._faals = [
            Faal(
                id=int(match.group(1)),
                poem_text=self._unescape_sql_text(match.group(2)),
                interpretation=self._unescape_sql_text(match.group(3)),
            )
            for match in self._ROW_PATTERN.finditer(content)
        ]

        if not self._faals:
            raise ValueError(f"هیچ فال حافظی در فایل SQL پیدا نشد: {self._sql_path}")

        self.logger.info(f"✅ {len(self._faals)} فال حافظ بارگذاری شد")

    @staticmethod
    def _unescape_sql_text(text: str) -> str:
        return (
            text.replace("\\r\\n", "\n")
            .replace("\\n", "\n")
            .replace("\\r", "\n")
            .replace("\\'", "'")
            .strip()
        )

    def get_random_faal(self) -> Optional[Faal]:
        if not self._faals:
            return None
        return random.choice(self._faals)

    def get_total_count(self) -> int:
        return len(self._faals)
