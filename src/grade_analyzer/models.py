from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Status(str, Enum):
    PASS = "Pass"
    FAIL = "Fail"


@dataclass(frozen=True)
class SubjectScore:
    subject: str
    score: float
    weight: float = 1.0

    def __post_init__(self) -> None:
        if not self.subject.strip():
            raise ValueError("Subject name cannot be empty.")
        if not (0.0 <= self.score <= 100.0):
            raise ValueError(f"Invalid score {self.score} for {self.subject}; expected 0..100.")
        if self.weight <= 0.0:
            raise ValueError(f"Weight for {self.subject} must be positive.")


@dataclass(frozen=True)
class StudentReport:
    student_id: str
    name: str
    scores: tuple[SubjectScore, ...]
    weighted_average: float
    grade: str
    status: Status


@dataclass(frozen=True)
class ClassSummary:
    total_students: int
    class_average: float
    pass_count: int
    fail_count: int
    pass_rate: float
    top_performer: str | None
    lowest_performer: str | None
    grade_distribution: dict[str, int] = field(default_factory=dict)