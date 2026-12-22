from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from .models import ClassSummary, Status, StudentReport, SubjectScore


@dataclass(frozen=True)
class GradeBand:
    min_score: float
    grade: str
    status: Status


DEFAULT_BANDS: tuple[GradeBand, ...] = (
    GradeBand(80.0, "A", Status.PASS),
    GradeBand(70.0, "B", Status.PASS),
    GradeBand(60.0, "C", Status.PASS),
    GradeBand(50.0, "D", Status.PASS),
    GradeBand(0.0, "F", Status.FAIL),
)


def evaluate_grade(average: float, bands: tuple[GradeBand, ...] = DEFAULT_BANDS) -> tuple[str, Status]:
    for band in sorted(bands, key=lambda b: b.min_score, reverse=True):
        if average >= band.min_score:
            return band.grade, band.status
    return "F", Status.FAIL


def build_student_report(
    student_id: str,
    name: str,
    scores: list[SubjectScore] | tuple[SubjectScore, ...],
    bands: tuple[GradeBand, ...] = DEFAULT_BANDS,
) -> StudentReport:
    if not scores:
        raise ValueError(f"No scores provided for {name}.")

    total_weight = sum(s.weight for s in scores)
    weighted_sum = sum(s.score * s.weight for s in scores)
    weighted_avg = round(weighted_sum / total_weight, 2)
    grade, status = evaluate_grade(weighted_avg, bands)

    return StudentReport(
        student_id=student_id.strip(),
        name=name.strip(),
        scores=tuple(scores),
        weighted_average=weighted_avg,
        grade=grade,
        status=status,
    )


def summarize_class(reports: list[StudentReport]) -> ClassSummary:
    if not reports:
        return ClassSummary(
            total_students=0,
            class_average=0.0,
            pass_count=0,
            fail_count=0,
            pass_rate=0.0,
            top_performer=None,
            lowest_performer=None,
            grade_distribution={},
        )

    total = len(reports)
    avg = round(sum(r.weighted_average for r in reports) / total, 2)
    passed = sum(1 for r in reports if r.status == Status.PASS)
    failed = total - passed
    pass_rate = round((passed / total) * 100.0, 2)

    top = max(reports, key=lambda r: (r.weighted_average, r.name))
    low = min(reports, key=lambda r: (r.weighted_average, r.name))
    dist = dict(sorted(Counter(r.grade for r in reports).items()))

    return ClassSummary(
        total_students=total,
        class_average=avg,
        pass_count=passed,
        fail_count=failed,
        pass_rate=pass_rate,
        top_performer=f"{top.name} ({top.weighted_average:.2f}%)",
        lowest_performer=f"{low.name} ({low.weighted_average:.2f}%)",
        grade_distribution=dist,
    )