"""Read and write JSON reports."""

import json
from datetime import datetime
from pathlib import Path

RESULTS = Path(__file__).resolve().parent.parent / "results"


def save(name: str, report: dict) -> Path:
    now = datetime.now()
    report = {"date": now.isoformat(timespec="seconds"), **report}
    path = RESULTS / f"{name}_{now:%Y%m%d_%H%M%S}.json"
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def load(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))
