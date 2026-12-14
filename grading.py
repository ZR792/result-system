"""Grading rules for the Student Result Management System.

All business rules live here as plain functions (no Flask code), so they can be
unit tested directly and used for control-flow / path-coverage analysis.
SRS reference: section 3.6 (Business Rules), BR-01 to BR-07.
"""
import math
from decimal import Decimal, ROUND_HALF_UP

# Maximum marks per component (BR-01). Total = 100.
COMPONENT_MAX = {"quiz": 10, "assignment": 10, "midterm": 30, "final": 50}
COMPONENT_LABEL = {"quiz": "Quiz", "assignment": "Assignment",
                   "midterm": "Midterm", "final": "Final"}

# Grading scale (BR-03): (minimum total, grade, grade points), highest first.
GRADE_SCALE = [
    (85, "A", 4.00),
    (80, "A-", 3.67),
    (75, "B+", 3.33),
    (71, "B", 3.00),
    (68, "B-", 2.67),
    (64, "C+", 2.33),
    (61, "C", 2.00),
    (58, "C-", 1.67),
    (55, "D+", 1.33),
    (50, "D", 1.00),
    (0, "F", 0.00),
]

MIN_CGPA_GOOD = 2.00  # BR-06


def _round_half_up(value, places=0):
    """Round like a teacher does: 0.5 always goes up (Python's round() does not)."""
    quant = Decimal(1).scaleb(-places)
    return Decimal(str(value)).quantize(quant, rounding=ROUND_HALF_UP)


def validate_component(component, value):
    """Check one marks component. Returns the value as float or raises ValueError."""
    if component not in COMPONENT_MAX:
        raise ValueError(f"Unknown component: {component}")
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError("Enter a number")
    if not math.isfinite(number):
        raise ValueError("Enter a number")
    maximum = COMPONENT_MAX[component]
    if number < 0 or number > maximum:
        raise ValueError(
            f"{COMPONENT_LABEL[component]} marks must be between 0 and {maximum}")
    return number


def calculate_total(quiz, assignment, midterm, final):
    """BR-02: sum of the four components, rounded to a whole number (0.5 rounds up)."""
    parts = {
        "quiz": validate_component("quiz", quiz),
        "assignment": validate_component("assignment", assignment),
        "midterm": validate_component("midterm", midterm),
        "final": validate_component("final", final),
    }
    raw = sum(Decimal(str(v)) for v in parts.values())
    return int(_round_half_up(raw))


def get_grade(total):
    """BR-03: map a whole-number total (0-100) to (letter grade, grade points)."""
    if isinstance(total, bool) or not isinstance(total, (int, float)):
        raise ValueError("Total must be a number")
    if total < 0 or total > 100:
        raise ValueError("Total must be between 0 and 100")
    for minimum, grade, points in GRADE_SCALE:
        if total >= minimum:
            return grade, points
    return "F", 0.00  # unreachable, kept for safety


def calculate_gpa(courses):
    """BR-04: credit-hour weighted average of grade points, rounded to 2 decimals.

    courses: list of (grade_points, credit_hours). Empty list -> 0.00.
    """
    total_hours = 0
    weighted = Decimal("0")
    for points, hours in courses:
        if hours <= 0:
            raise ValueError("Credit hours must be positive")
        weighted += Decimal(str(points)) * hours
        total_hours += hours
    if total_hours == 0:
        return 0.00
    return float(_round_half_up(weighted / total_hours, 2))


def calculate_cgpa(all_courses):
    """BR-05: same formula as GPA over every published course of every semester."""
    return calculate_gpa(all_courses)


def get_status(cgpa, has_f):
    """BR-06: academic status from CGPA and whether any F was earned this semester."""
    if cgpa < MIN_CGPA_GOOD:
        return "Probation"
    if has_f:
        return "Warning"
    return "Good Standing"


SEASON_ORDER = {"spring": 1, "summer": 2, "fall": 3}


def semester_key(semester):
    """Sort key so 'Spring 2026' comes before 'Fall 2026'."""
    parts = semester.split()
    try:
        return int(parts[-1]), SEASON_ORDER.get(parts[0].lower(), 0)
    except (ValueError, IndexError):
        return 0, 0
