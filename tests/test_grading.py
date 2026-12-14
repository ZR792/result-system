"""Unit tests for grading.py (black-box: EP, BVA, decision table)."""
import math
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import grading  # noqa: E402


# ---- BR-03 grading scale: boundary value analysis on every cutoff ----------
@pytest.mark.parametrize("total, grade, points", [
    (0, "F", 0.00), (49, "F", 0.00),
    (50, "D", 1.00), (54, "D", 1.00),
    (55, "D+", 1.33), (57, "D+", 1.33),
    (58, "C-", 1.67), (60, "C-", 1.67),
    (61, "C", 2.00), (63, "C", 2.00),
    (64, "C+", 2.33), (67, "C+", 2.33),
    (68, "B-", 2.67), (70, "B-", 2.67),
    (71, "B", 3.00), (74, "B", 3.00),
    (75, "B+", 3.33), (79, "B+", 3.33),
    (80, "A-", 3.67), (84, "A-", 3.67),
    (85, "A", 4.00), (100, "A", 4.00),
])
def test_get_grade_boundaries(total, grade, points):
    assert grading.get_grade(total) == (grade, points)


@pytest.mark.parametrize("bad", [-1, 101, 150, "80", None, True])
def test_get_grade_rejects_invalid_totals(bad):
    with pytest.raises(ValueError):
        grading.get_grade(bad)


# ---- BR-01 component limits: EP + BVA ---------------------------------------
@pytest.mark.parametrize("component, value", [
    ("quiz", 0), ("quiz", 10), ("assignment", 0), ("assignment", 10),
    ("midterm", 0), ("midterm", 30), ("final", 0), ("final", 50), ("final", "25.5"),
])
def test_validate_component_accepts_limits(component, value):
    assert grading.validate_component(component, value) == float(value)


@pytest.mark.parametrize("component, value, message", [
    ("quiz", -0.5, "Quiz marks must be between 0 and 10"),
    ("quiz", 10.5, "Quiz marks must be between 0 and 10"),
    ("assignment", 11, "Assignment marks must be between 0 and 10"),
    ("midterm", 31, "Midterm marks must be between 0 and 30"),
    ("final", 51, "Final marks must be between 0 and 50"),
    ("final", -1, "Final marks must be between 0 and 50"),
    ("quiz", "abc", "Enter a number"),
    ("quiz", "", "Enter a number"),
    ("quiz", None, "Enter a number"),
    ("quiz", "nan", "Enter a number"),
    ("quiz", "inf", "Enter a number"),
])
def test_validate_component_rejects(component, value, message):
    with pytest.raises(ValueError, match=message):
        grading.validate_component(component, value)


# ---- BR-02 total and rounding ------------------------------------------------
@pytest.mark.parametrize("parts, expected", [
    ((10, 10, 30, 50), 100),
    ((0, 0, 0, 0), 0),
    ((8.5, 8, 28, 40), 85),     # 84.5 rounds UP to 85 (grade A, not A-)
    ((8.4, 8, 28, 40), 84),     # 84.4 rounds down
    ((5, 5, 15, 24.5), 50),     # 49.5 rounds up to 50 (pass)
    ((5, 5, 15, 24.4), 49),
])
def test_calculate_total(parts, expected):
    assert grading.calculate_total(*parts) == expected


def test_calculate_total_rejects_invalid_component():
    with pytest.raises(ValueError):
        grading.calculate_total(10, 10, 31, 50)


# ---- BR-04 / BR-05 GPA and CGPA ----------------------------------------------
def test_gpa_weighted_by_credit_hours():
    # (4.00 x 3 + 2.00 x 4) / 7 = 2.857 -> 2.86
    assert grading.calculate_gpa([(4.00, 3), (2.00, 4)]) == 2.86


def test_gpa_single_course():
    assert grading.calculate_gpa([(3.33, 3)]) == 3.33


def test_gpa_all_fail():
    assert grading.calculate_gpa([(0.0, 3), (0.0, 4)]) == 0.00


def test_gpa_empty_list_is_zero():
    assert grading.calculate_gpa([]) == 0.00


def test_gpa_rejects_zero_credit_hours():
    with pytest.raises(ValueError):
        grading.calculate_gpa([(4.0, 0)])


def test_gpa_rounding_half_up():
    # (3.67 x 1 + 3.33 x 1) / 2 = 3.50 exactly; (2.33 + 2.00)/2 = 2.165 -> 2.17
    assert grading.calculate_gpa([(3.67, 1), (3.33, 1)]) == 3.50
    assert grading.calculate_gpa([(2.33, 1), (2.00, 1)]) == 2.17


def test_cgpa_uses_all_semesters():
    sem1 = [(4.00, 4), (3.33, 3)]
    sem2 = [(0.00, 3), (3.00, 3)]
    assert grading.calculate_cgpa(sem1 + sem2) == round((16 + 9.99 + 0 + 9) / 13, 2)


# ---- BR-06 status decision table ---------------------------------------------
@pytest.mark.parametrize("cgpa, has_f, status", [
    (2.00, False, "Good Standing"),   # R1
    (3.50, False, "Good Standing"),
    (2.00, True, "Warning"),          # R2
    (1.99, False, "Probation"),       # R3
    (1.99, True, "Probation"),        # R4
    (0.00, True, "Probation"),
])
def test_status_decision_table(cgpa, has_f, status):
    assert grading.get_status(cgpa, has_f) == status


def test_semester_ordering():
    sems = ["Fall 2026", "Spring 2026", "Fall 2025", "Summer 2026"]
    assert sorted(sems, key=grading.semester_key) == [
        "Fall 2025", "Spring 2026", "Summer 2026", "Fall 2026"]


def test_round_half_up_is_not_bankers_rounding():
    assert round(2.5) == 2  # Python default (why we don't use it)
    assert int(grading._round_half_up(2.5)) == 3
    assert not math.isnan(float(grading._round_half_up(0.125, 2)))
