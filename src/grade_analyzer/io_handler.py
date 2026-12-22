from __future__ import annotations

import csv
import json
from dataclasses import asdict
from pathlib import Path

from .grading import build_student_report
from .models import StudentReport, SubjectScore


def load_reports_from_csv(csv_path: Path) -> list[StudentReport]:
    """Expected columns: student_id, name, subject, score, weight (optional)."""
    grouped: dict[tuple[str, str], list[SubjectScore]] = {}

    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            sid = (row.get("student_id") or "").strip()
            name = (row.get("name") or "").strip()
            subject = (row.get("subject") or "").strip()
            raw_score = (row.get("score") or "").strip()
            raw_weight = (row.get("weight") or "1.0").strip()

            if not sid or not name or not subject or not raw_score:
                continue

            score_item = SubjectScore(
                subject=subject,
                score=float(raw_score),
                weight=float(raw_weight or 1.0),
            )
            grouped.setdefault((sid, name), []).append(score_item)

    return [
        build_student_report(sid, name, scores)
        for (sid, name), scores in grouped.items()
    ]


def export_reports_json(reports: list[StudentReport], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = [asdict(r) for r in reports]
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")