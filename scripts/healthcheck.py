from __future__ import annotations

import os
from pathlib import Path


def main() -> int:
    required_paths = [
        Path(path.strip())
        for path in os.getenv(
            "CSV_PATHS",
            "data/shereno.csv,data/poems.csv,data/train.csv",
        ).split(",")
        if path.strip()
    ]
    faal_path = Path(os.getenv("FAAL_SQL_PATH", "data/faals (1).sql"))
    missing_paths = [path for path in [*required_paths, faal_path] if not path.exists()]
    return 1 if missing_paths else 0


if __name__ == "__main__":
    raise SystemExit(main())
