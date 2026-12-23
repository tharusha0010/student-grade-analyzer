import pytest

from grade_analyzer.grading import build_student_report, summarize_class
from grade_analyzer.models import Status, SubjectScore


def test_weighted_average_and_pass_status():
    scores = [
        SubjectScore("Math", 90.0, weight=2.0),
        SubjectScore("ML", 70.0, weight=3.0),
    ]
    report = build_student_report("S01", "Nimal", scores)
    assert report.weighted_average == 78.0
    assert report.grade == "B"
    assert report.status == Status.PASS


def test_invalid_score_raises():
    with pytest.raises(ValueError):
        SubjectScore("Math", 120.0)


def test_class_summary_counts():
    r1 = build_student_report("S01", "A", [SubjectScore("X", 85.0)])
    r2 = build_student_report("S02", "B", [SubjectScore("X", 40.0)])
    summary = summarize_class([r1, r2])
    assert summary.total_students == 2
    assert summary.pass_count == 1
    assert summary.fail_count == 1
    assert summary.pass_rate == 50.0