"""Data models for the student grade management system."""

from dataclasses import dataclass, field, asdict
from typing import List


@dataclass
class Student:

    """
    A single student record.

    Fields are split into two groups:
    1. Identity / contact / academic info — required when creating a student
    2. Derived / processing state — filled in by StudentManager as it
        processes grades, attendance, etc. These have default values so
        callers don't have to specify them

    """

    # Required fields (set at creation time)

    name: str
    student_id: int
    email: str
    grades: List[int]
    attendance_count: int
    year: int
    major: str
    phone: str
    address: str
    emergency_contact: str
    enrollment_date: str
    is_international: bool

    # Derived fields (filled in later by the manager)

    final_grade: str = None
    gpa: float = None
    warning: bool = False
    status: str = "active"
    notes: List[str] = field(default_factory=list)
    scholarship_eligible: bool = False


    def __str__(self):

        """
        Human-readable representation: 'Alice Johnson (1001)'.

        """

        return f"{self.name} ({self.student_id})"


    def to_dict(self):

        """
        Return a dict of all fields. Thin wrapper around dataclasses.asdict.

        """

        return asdict(self)