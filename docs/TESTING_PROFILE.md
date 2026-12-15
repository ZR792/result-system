# Testing Profile

## Student Result Management System (SRMS)

> *[ Insert university logo here ]*

**SINDH MADRESSATUL ISLAM UNIVERSITY**<br>
Department of Software Engineering<br>
**Software Verification and Validation**

| | |
|---|---|
| **Course:** | Software Verification and Validation |
| **Submitted to:** | ______________________ |
| **Submitted by:** | ______________________<br>______________________<br>______________________ |
| **Program:** | BS Software Engineering |
| **Version:** | 0.1 (draft) |
| **Date:** | 15 December 2026 |

---

## Table of Contents

- [1.0 Introduction](#10-introduction)
- [2.0 Test Plan](#20-test-plan)
- [3.0 Test Design](#30-test-design)
  - [3.1 Equivalence Partitioning](#31-equivalence-partitioning)
  - [3.2 Boundary Value Analysis](#32-boundary-value-analysis)
  - [3.3 Decision Table Testing](#33-decision-table-testing)
  - [3.4 State Transition Testing](#34-state-transition-testing)
  - [3.5 White-Box Testing: Control Flow and Cyclomatic Complexity](#35-white-box-testing-control-flow-and-cyclomatic-complexity)
  - [3.6 Use-Case and Security Testing](#36-use-case-and-security-testing)
- [4.0 Test Cases](#40-test-cases)
- [5.0 Test Execution Results](#50-test-execution-results)
- [6.0 Defect Log](#60-defect-log)
- [7.0 Requirements Traceability Matrix](#70-requirements-traceability-matrix)
- [8.0 Test Summary Report](#80-test-summary-report)
- [Appendix A: Running the Tests](#appendix-a-running-the-tests)

---

## 1.0 Introduction

### 1.1 Purpose

This document is the testing profile of the Student Result Management System (SRMS). It records how the system was verified and validated against its Software Requirements Specification ([SRS.md](SRS.md)): the test plan, the techniques used to design test cases, the test cases with expected and actual results, the defects found, the traceability from every requirement to its tests, and a summary of the outcome.

### 1.2 Scope

Testing covers every functional requirement (REQ-01 to REQ-19), every business rule (BR-01 to BR-07), the validation messages of SRS section 7 and the non-functional requirements NFR-01 to NFR-08. It covers the Flask web application, the grading module (`grading.py`) and the demo-data loader (`seed.py`).

### 1.3 References

- [SRS.md](SRS.md): Software Requirements Specification for SRMS, the test basis. Requirement IDs in this document are the SRS IDs.
- IEEE Std 829-2008, Standard for Software and System Test Documentation.
- ISO/IEC/IEEE 29119-4:2021, Software testing: Test techniques.
- Source code and test suites: `grading.py`, `app.py`, `tests/test_grading.py`, `tests/test_app.py`, `tests/test_demo.py`.

### 1.4 Definitions

| Term | Meaning |
|---|---|
| TC | Test case. TC-nn are automated; MT-nn are manual. |
| EP | Equivalence partitioning |
| BVA | Boundary value analysis |
| CFG | Control flow graph |
| V(G) | Cyclomatic complexity of a CFG |
| RTM | Requirements traceability matrix |
| SUT | System under test |

---

## 2.0 Test Plan

### 2.1 Objectives

1. Show that every requirement in the SRS is met, with at least one test per requirement (NFR-08).
2. Show that every business rule produces the exact expected result at and around its boundaries.
3. Show that users can reach only their own role's pages and data.
4. Find and record defects in the code, the tests and the documents.

### 2.2 Test Items

| Item | Version | Notes |
|---|---|---|
| `grading.py` | current `main` | Business rules BR-01 to BR-06; pure functions with no web code |
| `app.py` | current `main` | Routes, access control, validation, result lifecycle (BR-07), demo mode |
| `seed.py` | current `main` | Demo data loader, also used by the demo reset |
| Templates and `static/style.css` | current `main` | User interface (SRS section 4.1) |
| [SRS.md](SRS.md) | 1.0 + changes in [PROGRESS.md](PROGRESS.md) | Reviewed as a test item: static testing of the requirements |

### 2.3 Features to Be Tested

All of SRS section 3 (REQ-01 to REQ-19 and BR-01 to BR-07), section 7 (validation rules and messages) and section 6 (NFR-01 to NFR-08).

### 2.4 Features Not to Be Tested

- Items listed as out of scope in SRS section 1.2 (admission, fees, attendance, notifications, mobile app).
- Third-party components (Flask, SQLAlchemy, Bootstrap, the browser). They are used as delivered.
- Load and stress testing beyond the demo data size named in NFR-05.

### 2.5 Approach

| Level | What is tested | How | Tool |
|---|---|---|---|
| Unit | `grading.py` functions in isolation | Black-box (EP, BVA, decision table) and white-box (basis paths) | PyTest, `tests/test_grading.py` |
| Integration | Routes + database + templates together | Flask test client against a fresh temporary SQLite database per test | PyTest, `tests/test_app.py` |
| System | End-to-end flows per role (use cases UC-01 to UC-03), demo mode | Flask test client; manual browser tests | PyTest, `tests/test_demo.py`, manual |
| Security | Role checks, data isolation, demo mode switched off | Negative tests (403, 404, redirect to login) | PyTest |
| Static | SRS and code reviewed against each other | Review; an automated check that every SRS section 7 message exists in the code | Manual review, `test_srs_section7_messages_exist_in_code` |
| Non-functional | Performance (NFR-05), usability (NFR-04), portability (NFR-07) | Timing measurement, inspection, manual checks | Python `time.perf_counter`, manual |

Each automated test creates its own temporary database, so tests are independent and can run in any order.

### 2.6 Test Environment

| Component | Version |
|---|---|
| Operating system | Windows 11 Pro |
| Python | 3.13.10 |
| Flask / Flask-SQLAlchemy / Flask-Login | 3.1.3 / 3.1.1 / 0.6.3 |
| SQLAlchemy | 2.1.10 |
| PyTest | 9.2.0 |
| Database | SQLite 3 (temporary file per test) |
| Browser (manual tests) | ______________________ (to be filled in when manual tests are run) |

### 2.7 Entry and Exit Criteria

**Entry:** the SRS is baselined; the code runs with `python app.py`; the demo data loads with `python seed.py`.

**Exit:**
- 100% of automated tests pass.
- Every Must requirement has at least one passing test (NFR-08).
- No open defect of severity High that affects a Must requirement.
- All manual tests have been executed and their results recorded.

### 2.8 Suspension and Resumption

Testing is suspended if the application does not start or the demo data cannot be loaded. It resumes when a fixed build is available, starting with the full automated suite.

### 2.9 Deliverables

This document, the three PyTest suites, the pytest run output (section 5), the defect log (section 6) and the RTM (section 7).

### 2.10 Roles

| Role | Name |
|---|---|
| Test lead | ______________________ |
| Test designer | ______________________ |
| Tester | ______________________ |

### 2.11 Risks

| Risk | Effect | Mitigation |
|---|---|---|
| Rounding differences (Python `round` uses banker's rounding) | Wrong totals at x.5 | BR-02 uses Decimal half-up; TC-25, TC-26 and TC-28 test it |
| Hiding buttons is mistaken for access control | Users reach other roles' pages | Server-side role checks; TC-44 to TC-46 |
| Demo mode left on in a real deployment | Anyone can log in without a password | Off by default; TC-97 to TC-99 |
| SRS and code drift apart | Tests check the wrong behaviour | Section 7 guard test (TC-96); SRS reviewed against code |

---

## 3.0 Test Design

### 3.1 Equivalence Partitioning

Each input is split into classes the system should treat the same way. One value from each class is tested; invalid classes are tested one at a time.

| Input | Valid classes | Invalid classes | Test cases |
|---|---|---|---|
| Quiz / assignment mark | V1: number 0–10 (whole or decimal) | I1: < 0 · I2: > 10 · I3: text · I4: empty · I5: NaN / Infinity | TC-14, TC-15, TC-18, TC-19, TC-22, TC-23 |
| Midterm mark | V1: number 0–30 | I1: < 0 · I2: > 30 · I3–I5 as above | TC-16, TC-20, TC-80 |
| Final mark | V1: number 0–50 | I1: < 0 · I2: > 50 · I3–I5 as above | TC-17, TC-21, TC-80 |
| Total passed to `get_grade` | V1: whole number 0–100 | I1: < 0 · I2: > 100 · I3: text · I4: None · I5: Boolean | TC-01 to TC-13 |
| Credit hours | V1: whole number 1–4 | I1: < 1 · I2: > 4 · I3: text | TC-54 |
| Current semester | V1: whole number 1–8 | I1: < 1 · I2: > 8 · I3: text · I4: empty | TC-49 |
| Offering semester | V1: "Spring/Summer/Fall YYYY" (any letter case) | I1: other season · I2: 2-digit year · I3: year only · I4: no space · I5: empty | TC-59, TC-61 |
| Email | V1: valid format, not used | I1: invalid format · I2: already used | TC-48, TC-67, TC-68, TC-71 |
| Password (new account or change) | V1: ≥ 8 characters | I1: < 8 characters · I2: empty (new account) | TC-68, TC-94 |
| Login | V1: registered email + right password | I1: right email + wrong password · I2: unknown email | TC-41, TC-42, TC-43 |
| Credit-hour list for GPA | V1: one or more courses with hours > 0 | I1: a course with hours ≤ 0 · (V2: empty list → 0.00) | TC-29 to TC-33 |

### 3.2 Boundary Value Analysis

Values are taken on each boundary and just outside it.

**Assessment components (BR-01)**

| Component | Range | Below min | Min | Max | Above max | Test cases |
|---|---|---|---|---|---|---|
| Quiz | 0–10 | −0.5 ✗ | 0 ✓ | 10 ✓ | 10.5 ✗, 11 ✗ | TC-14, TC-18, TC-80 |
| Assignment | 0–10 | — | 0 ✓ | 10 ✓ | 11 ✗ | TC-15, TC-19 |
| Midterm | 0–30 | — | 0 ✓ | 30 ✓ | 31 ✗ | TC-16, TC-20, TC-80 |
| Final | 0–50 | −1 ✗ | 0 ✓ | 50 ✓ | 51 ✗ | TC-17, TC-21 |

**Grading scale (BR-03):** both ends of every grade band are tested, 22 values in total. Together they test every boundary between two grades (for example 49/50 is the boundary between F and D).

| Band | Lower value | Upper value | Expected | Test case |
|---|---|---|---|---|
| F | 0 | 49 | F, 0.00 | TC-01 |
| D | 50 | 54 | D, 1.00 | TC-02 |
| D+ | 55 | 57 | D+, 1.33 | TC-03 |
| C- | 58 | 60 | C-, 1.67 | TC-04 |
| C | 61 | 63 | C, 2.00 | TC-05 |
| C+ | 64 | 67 | C+, 2.33 | TC-06 |
| B- | 68 | 70 | B-, 2.67 | TC-07 |
| B | 71 | 74 | B, 3.00 | TC-08 |
| B+ | 75 | 79 | B+, 3.33 | TC-09 |
| A- | 80 | 84 | A-, 3.67 | TC-10 |
| A | 85 | 100 | A, 4.00 | TC-11 |
| Outside | −1 | 101, 150 | ValueError | TC-12 |

**Rounding of the total (BR-02):** values either side of .5 at the two most important boundaries.

| Raw sum | Expected total | Why it matters | Test case |
|---|---|---|---|
| 84.4 | 84 (A-) | Just below the A boundary | TC-25 |
| 84.5 | 85 (A) | Half rounds up into A | TC-25 |
| 49.4 | 49 (F) | Just below the pass mark | TC-26 |
| 49.5 | 50 (D) | Half rounds up to a pass | TC-26 |

**Other numeric fields**

| Field | Range | Values tested | Test case |
|---|---|---|---|
| Credit hours | 1–4 | 0 ✗, 1 ✓, 4 ✓, 5 ✗, "x" ✗ | TC-54 |
| Current semester | 1–8 | 0 ✗, 1 ✓, 8 ✓, 9 ✗, "x" ✗, empty ✗ | TC-49 |
| Password length | ≥ 8 | 7 ✗ ("1234567"), 0 ✗, 5 ✗ ("short"), 10 ✓ | TC-68, TC-94 |
| CGPA for status | 2.00 | 1.99 → Probation, 2.00 → not Probation | TC-36 to TC-39 |

### 3.3 Decision Table Testing

**BR-06 academic status**

| Condition / Action | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| C1: CGPA ≥ 2.00 | Y | Y | N | N |
| C2: any F in this semester | N | Y | N | Y |
| **Status** | Good Standing | Warning | Probation | Probation |
| Test data (CGPA, F?) | (2.00, N), (3.50, N) | (2.00, Y) | (1.99, N) | (1.99, Y), (0.00, Y) |
| Test case | TC-36 | TC-37 | TC-38 | TC-39 |

All four rules are covered, and C1 is tested exactly on its boundary (2.00 and 1.99). The same table is exercised end to end by TC-87 (a published F with CGPA 0.00 → Probation) and the demo data (Ali: Good Standing, Areeba: Probation; TC-107).

**Marks submission (REQ-09, REQ-13)**

| Condition / Action | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| C1: every entered value is valid | Y | Y | Y | N |
| C2: action is Submit | N | Y | Y | – |
| C3: every student has all four marks | – | Y | N | – |
| **Saved?** | Yes | Yes | No | No |
| **Status after** | Draft | Submitted | Draft | Draft |
| **Message** | Marks saved | Results submitted to admin for publishing | Enter marks for all students before submitting | Some marks are invalid. Fix the highlighted rows; nothing was saved. |
| Test case | TC-79 | TC-82 | TC-81 | TC-80 |

### 3.4 State Transition Testing

Each offering's results follow BR-07.

```mermaid
stateDiagram-v2
    [*] --> Draft: Admin creates offering
    Draft --> Draft: Teacher saves draft
    Draft --> Submitted: Teacher submits (all students have all 4 marks)
    Submitted --> Draft: Admin sends back
    Submitted --> Published: Admin publishes
    Published --> Published: Any edit is rejected
```

**State table:** every state combined with every event. ✓ is a valid transition, ✗ a rejected one.

| State \ Event | Save marks | Submit | Send back | Publish | Enroll / remove |
|---|---|---|---|---|---|
| **Draft** | ✓ → Draft (TC-79) | ✓ → Submitted if complete (TC-82); else stays Draft (TC-81) | ✗ "Only submitted results can be sent back" (TC-86) | ✗ "Only submitted results can be published" (TC-84) | ✓ (TC-73, TC-76) |
| **Submitted** | ✗ "Results are locked and cannot be edited" (TC-83) | ✗ locked (same check as TC-83; not tested separately) | ✓ → Draft (TC-85) | ✓ → Published (TC-82) | ✓ allowed by the code (**not tested**) |
| **Published** | ✗ locked (same check as TC-83; **not tested in this state**) | ✗ locked (**not tested in this state**) | ✗ (**not tested in this state**) | ✗ (**not tested in this state**) | ✗ "Cannot change enrollments after results are published" (TC-77, TC-78) |

**Coverage:** all 5 transitions in the diagram are tested: create (TC-59), save (TC-79), submit (TC-82), send back (TC-85) and publish (TC-82). This is 100% transition (0-switch) coverage. Of the 9 combinations that must be rejected, 4 are tested and 5 are not. Enrolling while Submitted is allowed by the code, but the SRS does not say whether it should be, and no test covers it. The untested combinations are listed in section 8.4.

### 3.5 White-Box Testing: Control Flow and Cyclomatic Complexity

Cyclomatic complexity is V(G) = E − N + 2, where E is the number of edges and N the number of nodes. It equals the number of decisions + 1, and is the number of independent paths a basis-path test set needs.

#### `get_grade(total)` (BR-03)

```python
def get_grade(total):
    if isinstance(total, bool) or not isinstance(total, (int, float)):   # N1
        raise ValueError("Total must be a number")                       # N2
    if total < 0 or total > 100:                                         # N3
        raise ValueError("Total must be between 0 and 100")              # N4
    for minimum, grade, points in GRADE_SCALE:                           # N5
        if total >= minimum:                                             # N6
            return grade, points                                         # N7
    return "F", 0.00  # unreachable, kept for safety                     # N8
```

```mermaid
flowchart TD
    N1{"N1: total is a number<br>and not a bool?"} -- no --> N2["N2: raise ValueError"]
    N1 -- yes --> N3{"N3: total < 0<br>or total > 100?"}
    N3 -- yes --> N4["N4: raise ValueError"]
    N3 -- no --> N5{"N5: next band<br>in GRADE_SCALE?"}
    N5 -- yes --> N6{"N6: total >= minimum?"}
    N6 -- yes --> N7["N7: return grade, points"]
    N6 -- no --> N5
    N5 -- "no more bands" --> N8["N8: return F, 0.00"]
    N2 --> X((exit))
    N4 --> X
    N7 --> X
    N8 --> X
```

- Nodes N = 9 (N1–N8 and exit); edges E = 12.
- **V(G) = 12 − 9 + 2 = 5** (4 decisions: N1, N3, N5, N6, + 1).
- Counting each simple condition separately (N1 and N3 each have two), the condition-level complexity is 7.

| Path | Route | Input | Expected | Test case |
|---|---|---|---|---|
| P1 | N1 → N2 | "80", None, True | ValueError | TC-13 |
| P2 | N1 → N3 → N4 | −1, 101 | ValueError | TC-12 |
| P3 | N1 → N3 → N5 → N6 → N7 (first band) | 100 | A, 4.00 | TC-11 |
| P4 | N1 → N3 → N5 → N6 → N5 → … → N6 → N7 (loop repeats) | 49 | F, 0.00 (11th band) | TC-01 |
| P5 | N1 → N3 → N5 → N8 (loop ends without a match) | none possible | — | **Infeasible** |

P5 cannot happen. N3 guarantees total ≥ 0, and the last band has minimum 0, so the loop always returns at N7. Line N8 is unreachable code. It is recorded as defect BUG-05 (trivial). All feasible paths, every edge except N5 → N8, and every statement except N8 are covered.

#### `calculate_gpa(courses)` (BR-04, also used for BR-05)

```python
def calculate_gpa(courses):
    total_hours = 0                                       # N1
    weighted = Decimal("0")
    for points, hours in courses:                         # N2
        if hours <= 0:                                    # N3
            raise ValueError("Credit hours must be positive")   # N4
        weighted += Decimal(str(points)) * hours          # N5
        total_hours += hours
    if total_hours == 0:                                  # N6
        return 0.00                                       # N7
    return float(_round_half_up(weighted / total_hours, 2))     # N8
```

```mermaid
flowchart TD
    N1["N1: total_hours = 0, weighted = 0"] --> N2{"N2: next course?"}
    N2 -- yes --> N3{"N3: hours <= 0?"}
    N3 -- yes --> N4["N4: raise ValueError"]
    N3 -- no --> N5["N5: add points × hours"]
    N5 --> N2
    N2 -- "no more courses" --> N6{"N6: total_hours == 0?"}
    N6 -- yes --> N7["N7: return 0.00"]
    N6 -- no --> N8["N8: return rounded GPA"]
    N4 --> X((exit))
    N7 --> X
    N8 --> X
```

- Nodes N = 9; edges E = 11.
- **V(G) = 11 − 9 + 2 = 4** (3 decisions: N2, N3, N6, + 1).

| Path | Route | Input | Expected | Test case |
|---|---|---|---|---|
| P1 | N1 → N2 → N6 → N7 | [] | 0.00 | TC-32 |
| P2 | N1 → N2 → N3 → N4 | [(4.0, 0)] | ValueError | TC-33 |
| P3 | N1 → N2 → N3 → N5 → N2 → N6 → N8 | [(3.33, 3)] | 3.33 | TC-30 |
| P4 | N1 → N2 → N3 → N5 → N2 → N6 → N7 (loop ran, then total_hours = 0) | none possible | — | **Infeasible** |

P4 cannot happen: N3 rejects any course with hours ≤ 0, so after at least one pass through the loop total_hours is positive. Paths P1–P3 cover every node and every edge (100% statement and branch coverage of this function). TC-29, TC-31, TC-34 and TC-35 run the loop several times with different data.

### 3.6 Use-Case and Security Testing

| Use case (SRS section 8) | Main flow tested by | Alternate flows tested by |
|---|---|---|
| UC-01 Enter and Submit Marks | TC-79, TC-82 | 3a save draft: TC-79 · 5a invalid value: TC-80 · 5b missing marks: TC-81 |
| UC-02 Review and Publish Results | TC-82 | 3a send back: TC-85 |
| UC-03 View Results and Transcript | TC-82, TC-88, MT-01 | 1a no published results: TC-89 |

Security tests are negative tests: each one tries something a user must not be able to do.

| Threat | Test cases |
|---|---|
| Opening a page without logging in | TC-44 |
| Opening another role's page | TC-45 (5 role/page combinations), TC-93 |
| Teacher opening another teacher's course | TC-46 |
| Student seeing another student's results | TC-87, TC-91 |
| Using demo mode when it is off | TC-97, TC-98, TC-99 |
| Cross-site request forgery (CSRF) | Exploratory test: **failed**, see BUG-02 |

---

## 4.0 Test Cases

**Actual** is the observed result of the run on 15 December 2026. "As expected" means the actual result matched the expected result exactly.

### 4.1 Unit Tests: Business Rules (`tests/test_grading.py`)

| ID | Req. | Technique | Input | Expected result | Actual | Status | Automated test |
|---|---|---|---|---|---|---|---|
| TC-01 | BR-03 | BVA | total 0, 49 | F, 0.00 | As expected | Pass | test_get_grade_boundaries |
| TC-02 | BR-03 | BVA | 50, 54 | D, 1.00 | As expected | Pass | test_get_grade_boundaries |
| TC-03 | BR-03 | BVA | 55, 57 | D+, 1.33 | As expected | Pass | test_get_grade_boundaries |
| TC-04 | BR-03 | BVA | 58, 60 | C-, 1.67 | As expected | Pass | test_get_grade_boundaries |
| TC-05 | BR-03 | BVA | 61, 63 | C, 2.00 | As expected | Pass | test_get_grade_boundaries |
| TC-06 | BR-03 | BVA | 64, 67 | C+, 2.33 | As expected | Pass | test_get_grade_boundaries |
| TC-07 | BR-03 | BVA | 68, 70 | B-, 2.67 | As expected | Pass | test_get_grade_boundaries |
| TC-08 | BR-03 | BVA | 71, 74 | B, 3.00 | As expected | Pass | test_get_grade_boundaries |
| TC-09 | BR-03 | BVA | 75, 79 | B+, 3.33 | As expected | Pass | test_get_grade_boundaries |
| TC-10 | BR-03 | BVA | 80, 84 | A-, 3.67 | As expected | Pass | test_get_grade_boundaries |
| TC-11 | BR-03 | BVA | 85, 100 | A, 4.00 | As expected | Pass | test_get_grade_boundaries |
| TC-12 | BR-03 | BVA | −1, 101, 150 | ValueError | As expected | Pass | test_get_grade_rejects_invalid_totals |
| TC-13 | BR-03 | EP | "80", None, True | ValueError | As expected | Pass | test_get_grade_rejects_invalid_totals |
| TC-14 | BR-01 | BVA | quiz 0, 10 | Accepted | As expected | Pass | test_validate_component_accepts_limits |
| TC-15 | BR-01 | BVA | assignment 0, 10 | Accepted | As expected | Pass | test_validate_component_accepts_limits |
| TC-16 | BR-01 | BVA | midterm 0, 30 | Accepted | As expected | Pass | test_validate_component_accepts_limits |
| TC-17 | BR-01 | BVA, EP | final 0, 50, "25.5" | Accepted (decimal string → 25.5) | As expected | Pass | test_validate_component_accepts_limits |
| TC-18 | BR-01 | BVA | quiz −0.5, 10.5 | "Quiz marks must be between 0 and 10" | As expected | Pass | test_validate_component_rejects |
| TC-19 | BR-01 | BVA | assignment 11 | "Assignment marks must be between 0 and 10" | As expected | Pass | test_validate_component_rejects |
| TC-20 | BR-01 | BVA | midterm 31 | "Midterm marks must be between 0 and 30" | As expected | Pass | test_validate_component_rejects |
| TC-21 | BR-01 | BVA | final 51, −1 | "Final marks must be between 0 and 50" | As expected | Pass | test_validate_component_rejects |
| TC-22 | BR-01 | EP | "abc", "", None | "Enter a number" | As expected | Pass | test_validate_component_rejects |
| TC-23 | BR-01 | EP | "nan", "inf" | "Enter a number" | As expected | Pass | test_validate_component_rejects |
| TC-24 | BR-02 | EP | (10, 10, 30, 50); (0, 0, 0, 0) | 100; 0 | As expected | Pass | test_calculate_total |
| TC-25 | BR-02 | BVA | (8.5, 8, 28, 40) = 84.5; (8.4, 8, 28, 40) = 84.4 | 85; 84 | As expected | Pass | test_calculate_total |
| TC-26 | BR-02 | BVA | (5, 5, 15, 24.5) = 49.5; (5, 5, 15, 24.4) = 49.4 | 50; 49 | As expected | Pass | test_calculate_total |
| TC-27 | BR-02 | EP | (10, 10, 31, 50) | ValueError | As expected | Pass | test_calculate_total_rejects_invalid_component |
| TC-28 | BR-02 | White-box | half-up helper on 2.5 | 3 (Python `round` gives 2) | As expected | Pass | test_round_half_up_is_not_bankers_rounding |
| TC-29 | BR-04 | EP | [(4.00, 3), (2.00, 4)] | 2.86 | As expected | Pass | test_gpa_weighted_by_credit_hours |
| TC-30 | BR-04 | Path P3 | [(3.33, 3)] | 3.33 | As expected | Pass | test_gpa_single_course |
| TC-31 | BR-04 | EP | [(0, 3), (0, 4)] | 0.00 | As expected | Pass | test_gpa_all_fail |
| TC-32 | BR-04 | Path P1 | [] | 0.00 | As expected | Pass | test_gpa_empty_list_is_zero |
| TC-33 | BR-04 | Path P2 | [(4.0, 0)] | ValueError | As expected | Pass | test_gpa_rejects_zero_credit_hours |
| TC-34 | BR-04 | BVA | [(3.67, 1), (3.33, 1)]; [(2.33, 1), (2.00, 1)] | 3.50; 2.17 (2.165 rounds up) | As expected | Pass | test_gpa_rounding_half_up |
| TC-35 | BR-05 | EP | two semesters, 4 courses, 13 credit hours | 2.69 | As expected | Pass | test_cgpa_uses_all_semesters |
| TC-36 | BR-06 | Decision table R1 | (2.00, no F); (3.50, no F) | Good Standing | As expected | Pass | test_status_decision_table |
| TC-37 | BR-06 | Decision table R2 | (2.00, F) | Warning | As expected | Pass | test_status_decision_table |
| TC-38 | BR-06 | Decision table R3 | (1.99, no F) | Probation | As expected | Pass | test_status_decision_table |
| TC-39 | BR-06 | Decision table R4 | (1.99, F); (0.00, F) | Probation | As expected | Pass | test_status_decision_table |
| TC-40 | BR-05 | EP | Fall 2026, Spring 2026, Fall 2025, Summer 2026 | Fall 2025, Spring 2026, Summer 2026, Fall 2026 | As expected | Pass | test_semester_ordering |

### 4.2 Integration and System Tests (`tests/test_app.py`)

Unless stated otherwise, each test starts from a fixture with: the admin, two teachers (T1, T2), two students (SE-001, SE-002), two courses (SE301 with T1 and both students enrolled; CS201 with T2 and nobody enrolled), all in Fall 2026, all Draft.

| ID | Req. | Technique | Steps / input | Expected result | Actual | Status | Automated test |
|---|---|---|---|---|---|---|---|
| TC-41 | REQ-01, REQ-02 | EP | Log in as teacher with the right password | Teacher dashboard "My courses" | As expected | Pass | test_login_success_redirects_to_role_dashboard |
| TC-42 | REQ-01 | EP | Right email, wrong password | "Invalid email or password"; not logged in | As expected | Pass | test_login_wrong_password |
| TC-43 | REQ-01 | EP | Unknown email | "Invalid email or password" | As expected | Pass | test_login_unknown_email |
| TC-44 | REQ-16 | Security | Open /admin without logging in | Redirect (302) to /login | As expected | Pass | test_pages_require_login |
| TC-45 | REQ-16 | Security | Student → /admin, /teacher; teacher → /admin/students, /student; admin → /teacher | 403 "Access denied" each time | As expected | Pass | test_wrong_role_gets_403 |
| TC-46 | REQ-07 | Security | T1 opens T2's offering | 403 | As expected | Pass | test_teacher_cannot_open_other_teachers_course |
| TC-47 | REQ-03 | EP | Add student with roll no. SE-001 | "Roll number already exists" | As expected | Pass | test_duplicate_roll_number_rejected |
| TC-48 | REQ-03 | EP | Email "not-an-email" | "Enter a valid email" | As expected | Pass | test_invalid_email_rejected |
| TC-49 | REQ-03 | BVA | Semester 0, 1, 8, 9, "x", empty | 1 and 8 saved; others "Semester must be between 1 and 8", nothing saved | As expected | Pass | test_student_semester_boundaries |
| TC-50 | REQ-03 | EP | Empty roll number | "Roll number is required" | As expected | Pass | test_roll_number_required |
| TC-51 | REQ-03 | Use case | Edit name and semester, password left blank | "Student saved"; old password still works | As expected | Pass | test_admin_edits_student_keeps_password |
| TC-52 | REQ-03 | Negative | Delete a student with published results | "Cannot delete a student with published results"; student kept | As expected | Pass | test_cannot_delete_student_with_published_results |
| TC-53 | REQ-03 | Use case | Delete a student without published results | "Student deleted"; user and enrollments removed | As expected | Pass | test_delete_student_without_published_results |
| TC-54 | REQ-04 | BVA | Credit hours 0, 1, 4, 5, "x" | 1 and 4 saved; others "Credit hours must be between 1 and 4" | As expected | Pass | test_course_credit_hours_boundaries |
| TC-55 | REQ-04 | EP | Add course code "se301" (exists as SE301) | "Course code already exists" | As expected | Pass | test_duplicate_course_code_rejected |
| TC-56 | REQ-04 | EP | Code " " and empty title | "Course code is required" and "Course title is required" | As expected | Pass | test_course_code_and_title_required |
| TC-57 | REQ-04 | Negative | Delete SE301 (has enrollments) | "Cannot delete a course with enrolled students" | As expected | Pass | test_cannot_delete_course_with_enrollments |
| TC-58 | REQ-04 | Use case | Delete CS201 (offering has no students) | "Course deleted"; its offering deleted too | As expected | Pass | test_delete_course_also_deletes_its_empty_offerings |
| TC-59 | REQ-05 | EP | Create SE301 with T2 for "spring 2027" | "Course offering created"; stored as "Spring 2027", Draft | As expected | Pass | test_admin_creates_offering |
| TC-60 | REQ-05 | Negative | Create SE301 for Fall 2026 again | "This course is already offered in that semester"; still 1 | As expected | Pass | test_duplicate_offering_rejected |
| TC-61 | REQ-05 | EP | Semester "Autumn 2026", "Fall 26", "2026", "Fall2026", "" | "Semester must look like 'Fall 2026'"; nothing created | As expected | Pass | test_offering_semester_format_rejected |
| TC-62 | REQ-05 | EP | No course; a student chosen as teacher | "Select a course" and "Select a teacher" | As expected | Pass | test_offering_requires_course_and_teacher |
| TC-63 | REQ-05 | Use case | Delete CS201 offering (no students) | "Course offering deleted"; course kept | As expected | Pass | test_delete_offering_without_enrollments |
| TC-64 | REQ-05 | Negative | Delete SE301 offering (2 students) | "Cannot delete an offering with enrolled students" | As expected | Pass | test_cannot_delete_offering_with_enrollments |
| TC-65 | REQ-05 | Negative | Delete T1 (assigned) | "Cannot delete a teacher assigned to a course offering" | As expected | Pass | test_cannot_delete_assigned_teacher |
| TC-66 | REQ-05 | Use case | Delete T2's offering, then T2 | "Teacher deleted" | As expected | Pass | test_delete_unassigned_teacher |
| TC-67 | REQ-05 | Use case | Add teacher "T3@Test.com" and log in | "Teacher saved"; email stored lower-case; login works | As expected | Pass | test_admin_adds_teacher_who_can_log_in |
| TC-68 | REQ-05 | EP, BVA | Empty name; bad email; existing email; empty password; 7-character password | Matching message for each; no teacher created | As expected | Pass | test_add_teacher_validation |
| TC-69 | REQ-05 | Use case | Edit T1's name, password blank | "Teacher saved"; old password works | As expected | Pass | test_admin_edits_teacher_keeps_password |
| TC-70 | REQ-05 | Use case | Admin sets T1's password to newpass123 | Old password rejected, new one works | As expected | Pass | test_admin_changes_teacher_password |
| TC-71 | REQ-05 | Negative | Change T1's email to T2's | "Email already exists"; email unchanged | As expected | Pass | test_edit_teacher_to_existing_email_rejected |
| TC-72 | REQ-05 | Negative | Open teacher edit URL with a student's id | 404 | As expected | Pass | test_edit_teacher_url_rejects_non_teacher |
| TC-73 | REQ-06 | Use case | Enroll both students in CS201 | "2 student(s) enrolled" | As expected | Pass | test_admin_enrolls_students |
| TC-74 | REQ-06 | Negative | Enroll with nobody selected | "No students selected" | As expected | Pass | test_enroll_with_no_students_selected |
| TC-75 | REQ-06 | Negative | Enroll SE-001 in SE301 again | Still one enrollment | As expected | Pass | test_enrolling_twice_creates_no_duplicate |
| TC-76 | REQ-06 | Use case | Remove an enrolled student | "Student removed from the course" | As expected | Pass | test_admin_removes_student |
| TC-77 | REQ-06 | State | Enroll a new student after SE301 is published | "Cannot change enrollments after results are published" | As expected | Pass | test_cannot_enroll_after_publish |
| TC-78 | REQ-06 | State | Remove a student after publishing | Same message; enrollment kept | As expected | Pass | test_cannot_remove_student_after_publish |
| TC-79 | REQ-08, REQ-10 | EP | Save (8.5, 8, 28, 40) and (5, 5, 15, 24) | Totals 85 (A, 4.00) and 49 (F) stored | As expected | Pass | test_valid_marks_saved_and_graded |
| TC-80 | REQ-09 | BVA, EP | One bad row: midterm 31; quiz 11; quiz −1; final "abc"; assignment blank; quiz blank | Row message ("Midterm marks must be between 0 and 30", …, "Assignment: Enter a number", "Quiz: Enter a number") and "Some marks are invalid. Fix the highlighted rows; nothing was saved."; no marks stored | As expected | Pass | test_invalid_marks_rejected_nothing_saved |
| TC-81 | REQ-13 | Decision table | Submit with one student's marks missing | "Enter marks for all students before submitting" | As expected | Pass | test_submit_requires_all_students |
| TC-82 | REQ-13, REQ-14 | State | Submit → student checks → admin publishes → student checks | Submitted; student sees "No published results yet"; Published; student sees 4.00 and Good Standing | As expected | Pass | test_lifecycle_draft_submitted_published |
| TC-83 | REQ-13 | State | Teacher saves after submitting | "Results are locked and cannot be edited"; marks unchanged | As expected | Pass | test_teacher_cannot_edit_after_submit |
| TC-84 | REQ-13 | State | Admin publishes a Draft | "Only submitted results can be published" | As expected | Pass | test_cannot_publish_a_draft |
| TC-85 | REQ-13 | State | Admin sends back a Submitted offering | Status Draft | As expected | Pass | test_send_back_returns_to_draft |
| TC-86 | REQ-13 | State | Admin sends back a Draft | "Only submitted results can be sent back"; still Draft | As expected | Pass | test_cannot_send_back_a_draft |
| TC-87 | REQ-12, REQ-14 | Security, decision table | SE-002 (total 49) opens their results after publishing | "Probation"; SE-001's name not shown | As expected | Pass | test_student_sees_only_own_results_and_status |
| TC-88 | REQ-15 | System | Student opens transcript after publishing | Name, roll no., Fall 2026, SE301, "GPA 4.00", "CGPA 4.00", Good Standing, Print button | As expected | Pass | test_student_transcript_shows_published_semester |
| TC-89 | REQ-15 | State | Transcript while results are only Submitted | "No published results yet"; SE301 not shown | As expected | Pass | test_transcript_hides_unpublished_results |
| TC-90 | REQ-15, BR-05 | System | Spring 2026 CS201 = 70 (B-), Fall 2026 SE301 = 100 (A) | Spring listed first; GPA 2.67, CGPA 2.67; then CGPA 3.24 | As expected | Pass | test_transcript_orders_semesters_and_calculates_cgpa |
| TC-91 | REQ-15 | Security | Admin opens SE-002's transcript | SE-002's data only | As expected | Pass | test_admin_views_any_student_transcript |
| TC-92 | REQ-15 | Negative | Admin opens transcript of student 999 | 404 | As expected | Pass | test_admin_transcript_unknown_student_is_404 |
| TC-93 | REQ-15, REQ-16 | Security | Student opens the admin transcript URL | 403 | As expected | Pass | test_student_cannot_open_admin_transcript |
| TC-94 | REQ-17 | BVA | New password "short" | "Password must be at least 8 characters" | As expected | Pass | test_change_password_min_length |
| TC-95 | REQ-17 | EP | Wrong current password | "Current password is incorrect"; old password still works | As expected | Pass | test_change_password_wrong_current_password |
| TC-96 | SRS §7 | Static | Read every message in SRS section 7 | Each one is produced by the code | As expected | Pass | test_srs_section7_messages_exist_in_code |

### 4.3 Demo Mode Tests (`tests/test_demo.py`)

These tests load the full demo data (`seed.load_demo_data()`) into a temporary database.

| ID | Req. | Technique | Steps / input | Expected result | Actual | Status | Automated test |
|---|---|---|---|---|---|---|---|
| TC-97 | REQ-18, NFR-01 | Security | Create the app without settings | DEMO_MODE is False | As expected | Pass | test_demo_mode_is_off_by_default |
| TC-98 | REQ-18, NFR-01 | Security | Demo mode off: POST /demo/switch/admin, /demo/reset; open login page | 404, 404; no demo accounts on the page | As expected | Pass | test_demo_routes_return_404_when_demo_mode_off |
| TC-99 | REQ-18, NFR-01 | Security | Demo mode off: try to switch, then open /admin | Redirect to login | As expected | Pass | test_demo_switch_cannot_bypass_login_when_off |
| TC-100 | REQ-18 | System | Open login page | "Quick demo access" with all 6 accounts | As expected | Pass | test_login_page_lists_demo_accounts |
| TC-101 | REQ-18 | System | Choose Mr. Bilal Ahmed | "Now viewing as Mr. Bilal Ahmed"; My courses with CS302L | As expected | Pass | test_switch_logs_in_without_password |
| TC-102 | REQ-18 | Security | Switch to admin, then to Hamza, then open /admin | Admin dashboard; Hamza's dashboard; 403 | As expected | Pass | test_switch_between_roles_in_one_session |
| TC-103 | REQ-18 | Negative | Switch to key "nobody" | 404 | As expected | Pass | test_switch_unknown_account_is_404 |
| TC-104 | REQ-18 | Negative | GET instead of POST | 405 | As expected | Pass | test_switch_requires_post |
| TC-105 | REQ-18 | Negative | Switch to an account whose email was changed | "That demo account no longer exists. Reset the demo data." | As expected | Pass | test_switch_to_deleted_account_warns |
| TC-106 | REQ-18 | System | Look at the sidebar as admin | Demo panel with Reset demo data | As expected | Pass | test_sidebar_shows_demo_panel |
| TC-107 | REQ-18, BR-06 | Decision table | Switch to Ali; to Areeba | Good Standing; Probation | As expected | Pass | test_demo_students_show_documented_status |
| TC-108 | REQ-19 | State | Publish SE301, add a course, then reset | "Demo data has been reset"; course gone; 5 courses, 10 students; original statuses | As expected | Pass | test_reset_restores_demo_data |
| TC-109 | REQ-19 | System | Reset while viewing as Hamza | Still logged in as Hamza | As expected | Pass | test_reset_keeps_you_logged_in_as_the_same_user |
| TC-110 | REQ-19 | System | Reset while logged out | Data reset; login page shown | As expected | Pass | test_reset_from_login_page_works_when_logged_out |

### 4.4 Manual Test Cases

These need a real browser or a person's judgement. Record the actual result, date and tester when each one is run.

| ID | Req. | Steps | Expected result | Actual | Status |
|---|---|---|---|---|---|
| MT-01 | REQ-15 | Log in as student1, open Transcript, click Print | Print preview shows only the transcript (no sidebar, top bar or buttons), in the light theme | | Not run |
| MT-02 | REQ-15 | As admin, Students → Transcript for SE-003, click Print | Same as MT-01 for that student | | Not run |
| MT-03 | REQ-10 | As bilal, open CS302L and type marks in an empty row | Total and grade update while typing; a value above the maximum turns red | | Not run |
| MT-04 | SRS §4.1 | Click the moon icon; reload; switch back | Dark theme applied, kept after reload, light theme restored | | Not run |
| MT-05 | SRS §4.1 | Narrow the browser to phone width | Sidebar becomes a slide-out menu opened by the ☰ button | | Not run |
| MT-06 | NFR-04 | From each dashboard, count clicks to every task in SRS section 2.2 | Every task within 3 clicks | | Not run |
| MT-07 | NFR-05 | Time every page with the demo data (section 5.3) | Each page under 2 seconds | Slowest median 61.7 ms (teacher dashboard); slowest single request 236.9 ms (first request after start) | Pass |
| MT-08 | NFR-07 | Run the 3 commands of SRS section 10 on a second OS (macOS or Linux) | App starts; `pytest` passes | | Not run |
| MT-09 | SRS §2.6 | Disconnect from the internet and reload | Pages work but look plain | | Not run |
| MT-10 | SRS §2.4 | Repeat MT-01 to MT-05 in Chrome, Edge and Firefox | Same behaviour in each | | Not run |

---

## 5.0 Test Execution Results

### 5.1 Automated Run

Command: `pytest -v`, run on 15 December 2026 in the environment of section 2.6.

| Suite | Tests | Passed | Failed | Skipped |
|---|---|---|---|---|
| tests/test_grading.py (unit) | 70 | 70 | 0 | 0 |
| tests/test_app.py (integration and system) | 82 | 82 | 0 | 0 |
| tests/test_demo.py (demo mode) | 15 | 15 | 0 | 0 |
| **Total** | **167** | **167** | **0** | **0** |

PyTest counts each parametrized value as a separate test, which is why there are more PyTest tests (167) than test cases in section 4 (110 automated).

### 5.2 Screenshot

> *[ Insert a screenshot of the `pytest -v` run showing "167 passed" ]*

### 5.3 Performance Measurement (NFR-05)

Server response time for each page with the demo data (10 students, 5 courses). Each page was requested 7 times through the Flask test client and the median is reported. Browser rendering and network time are not included.

| Page | Median (ms) | Slowest (ms) |
|---|---|---|
| Login (first request after start) | 236.9 | — |
| Admin dashboard | 25.0 | 95.4 |
| Students list | 36.6 | 63.4 |
| Offerings | 22.1 | 47.8 |
| Offering detail | 53.1 | 104.2 |
| Results review | 19.0 | 34.9 |
| Admin transcript view | 26.0 | 47.1 |
| Teacher: My courses | 61.7 | 119.6 |
| Teacher: marks entry | 48.1 | 84.1 |
| Student dashboard | 22.3 | 53.9 |
| Student results | 22.7 | 49.3 |
| Student transcript | 22.7 | 23.6 |

Every page is answered in well under the 2-second limit.

---

## 6.0 Defect Log

Severity: **High** (a Must requirement fails or data can be changed without permission), **Medium** (a requirement is partly met or there is a security weakness with a work-around), **Low** (minor or cosmetic), **Trivial** (no effect on users).

### 6.1 Code Defects

| ID | Found | Found by | Description | Steps to reproduce | Severity | Status |
|---|---|---|---|---|---|---|
| BUG-01 | 14 Dec 2026 | Manual run | `python seed.py` crashed with "PermissionError: The process cannot access the file because it is being used by another process" while the app was running, because it deleted `app.db`. | Start `python app.py`, then run `python seed.py`. | Medium | **Closed** 15 Dec 2026: the tables are now emptied and refilled instead of deleting the file. Verified by TC-108 to TC-110. |
| BUG-02 | 15 Dec 2026 | Exploratory security test | No protection against cross-site request forgery (CSRF). POST forms have no token, so a page on another website can make a logged-in admin's browser publish results, delete records or change passwords. Breaks the intent of NFR-01. | Logged in as admin, send `POST /admin/offerings/3/publish` with no token and a foreign `Referer`. The offering is published. | Medium | **Open.** Fix: add CSRF tokens (for example Flask-WTF `CSRFProtect`) and a test that a POST without a token is rejected. |
| BUG-03 | 15 Dec 2026 | Exploratory security test | Open redirect: after Publish and Send back the app redirects to the request's `Referer` header, which can be another website. | Same request as BUG-02: the response redirects to `https://evil.example/`. | Low | **Open.** Fix: redirect only to URLs on the same site, or always to a fixed page. |
| BUG-04 | 15 Dec 2026 | White-box analysis (section 3.5) | `get_grade` ends with `return "F", 0.00`, which can never run (path P5 is infeasible). | Not reachable by any input. | Trivial | **Open.** Either remove the line or keep it as documented defensive code. |
| BUG-05 | 15 Dec 2026 | Review | The Results review page sorts semesters alphabetically, so "Fall 2025" < "Fall 2026" < "Spring 2026" is not chronological. The Offerings page sorts chronologically. | Create offerings in Spring 2026 and Fall 2025 and open Results review. | Low | **Open.** Fix: sort with `grading.semester_key`. |
| BUG-06 | 15 Dec 2026 | Code inspection | A default secret key (`"svv-project-dev-key"`) is written in `app.py`, and `python app.py` runs in debug mode. Both are acceptable for a local demo but not for a deployment. | Read `app.py`. | Low | **Open.** Document that `SECRET_KEY` must be set and debug turned off outside a demo. |

### 6.2 Documentation Defects (Static Testing of the SRS)

Found by reviewing the SRS against the code. All are closed; the history is in [PROGRESS.md](PROGRESS.md).

| ID | Found | Description | Severity | Status |
|---|---|---|---|---|
| DOC-01 | 14 Dec 2026 | SRS section 7 had 17 rows; the complete list needs 32. Messages the code shows, such as "Current password is incorrect" and "Cannot delete a student with published results", were missing, and Quiz and Assignment shared one row that showed only the Quiz message. | Medium | Closed 14 Dec 2026 |
| DOC-02 | 14 Dec 2026 | BR-04 said an empty semester "has no GPA", but `calculate_gpa([])` returns 0.00. | Low | Closed 14 Dec 2026 (BR-04 states both) |
| DOC-03 | 14 Dec 2026 | REQ-04 and REQ-05 left out that deleting a course deletes its empty offerings, that offerings can be deleted, and that offerings cannot be edited. | Low | Closed 14 Dec 2026 |
| DOC-04 | 14 Dec 2026 | SRS section 4.1 named only green and red alerts; the app also uses blue and yellow. | Trivial | Closed 14 Dec 2026 |
| DOC-05 | 14 Dec 2026 | `grading.py` pointed to SRS section 3.3 for the business rules; they are in section 3.6. | Trivial | Closed 14 Dec 2026 |

### 6.3 Test-Ware Defects

| ID | Found | Description | Status |
|---|---|---|---|
| TW-01 | 15 Dec 2026 | `test_switch_to_deleted_account_warns` deleted a teacher who still had offerings, so the database refused with an IntegrityError and the test failed for the wrong reason. | Closed 15 Dec 2026: the test now changes the account's email instead. |

---

## 7.0 Requirements Traceability Matrix

### 7.1 Functional Requirements

| Req. | Priority | Test cases | Technique(s) | Result |
|---|---|---|---|---|
| REQ-01 | Must | TC-41, TC-42, TC-43 | EP | Pass |
| REQ-02 | Must | TC-41 | System | Pass |
| REQ-03 | Must | TC-47 to TC-53 | BVA, EP, negative | Pass |
| REQ-04 | Must | TC-54 to TC-58 | BVA, EP, negative | Pass |
| REQ-05 | Must | TC-59 to TC-72 | EP, BVA, negative, use case | Pass |
| REQ-06 | Must | TC-73 to TC-78 | State, negative | Pass |
| REQ-07 | Must | TC-46 | Security | Pass |
| REQ-08 | Must | TC-79 | System | Pass |
| REQ-09 | Must | TC-14 to TC-23, TC-80 | BVA, EP | Pass |
| REQ-10 | Must | TC-24 to TC-28, TC-01 to TC-11, TC-79, MT-03 | BVA, white-box | Pass (MT-03 not run) |
| REQ-11 | Must | TC-29 to TC-35, TC-90 | EP, BVA, white-box | Pass |
| REQ-12 | Must | TC-36 to TC-39, TC-87, TC-107 | Decision table | Pass |
| REQ-13 | Must | TC-81 to TC-86 | State transition, decision table | Pass |
| REQ-14 | Must | TC-82, TC-87 | Security | Pass |
| REQ-15 | Should | TC-88 to TC-93, MT-01, MT-02 | System, security | Pass (MT-01, MT-02 not run) |
| REQ-16 | Must | TC-44, TC-45, TC-93 | Security | Pass |
| REQ-17 | Should | TC-94, TC-95 | BVA, EP | Pass |
| REQ-18 | Should | TC-97 to TC-107 | Security, EP, system | Pass |
| REQ-19 | Should | TC-108 to TC-110 | State, system | Pass |
| BR-01 to BR-07 | — | See REQ-09 to REQ-13 above | — | Pass |
| SRS §7 messages | — | TC-96 (and the message checks in the test cases above) | Static | Pass |

### 7.2 Non-Functional Requirements

| Req. | Category | Verified by | Result |
|---|---|---|---|
| NFR-01 | Security | TC-44 to TC-46, TC-87, TC-93, TC-97 to TC-99; inspection that passwords are stored with Werkzeug salted hashes | **Partly met:** role checks pass; CSRF missing (BUG-02, BUG-03) |
| NFR-02 | Data integrity | TC-47, TC-55, TC-60, TC-71, TC-75 (duplicates rejected); unique constraints in `models.py` | Pass |
| NFR-03 | Reliability | TC-80 (nothing saved when any value is invalid), TC-79 (totals recalculated on the server) | Pass |
| NFR-04 | Usability | MT-06 | Not run |
| NFR-05 | Performance | MT-07 (section 5.3) | Pass |
| NFR-06 | Maintainability | Inspection: `grading.py` imports only `math` and `decimal`, no web code; all business rules in one module | Pass |
| NFR-07 | Portability | Windows 11 (all automated tests); MT-08 for a second OS | Partly verified (MT-08 not run) |
| NFR-08 | Testability | This matrix: every Must requirement has at least one passing automated test | Pass |

---

## 8.0 Test Summary Report

### 8.1 Summary

The automated suite of 167 PyTest tests (110 test cases) was run on 15 December 2026 and **all passed**. Every functional requirement, REQ-01 to REQ-19, and every business rule, BR-01 to BR-07, has at least one passing automated test. One manual test (MT-07, performance) has been run and passed; nine manual tests are still to be run.

### 8.2 Results at a Glance

| Measure | Value |
|---|---|
| Automated tests run / passed | 167 / 167 (100%) |
| Automated test cases | 110 |
| Manual test cases run / passed | 1 / 1 (9 not run) |
| Requirements with a passing test | 19 / 19 functional; 5 / 8 non-functional fully verified (NFR-01 and NFR-07 partly, NFR-04 not yet) |
| Defects found | 6 code, 5 documentation, 1 test-ware |
| Defects closed | 1 code, 5 documentation, 1 test-ware |
| Defects open | 5 code: 1 Medium (BUG-02), 3 Low, 1 Trivial |

### 8.3 Coverage

- **Requirements coverage:** 100% of functional requirements (section 7.1).
- **Business-rule boundaries:** every grade boundary (22 values), every component limit and the rounding at 49.5 and 84.5.
- **Decision tables:** all 4 rules of BR-06 and all 4 rules of the marks-submission table.
- **State transitions:** all 5 transitions of BR-07; 4 of the 9 combinations that must be rejected.
- **Basis paths:** all feasible paths of `get_grade` (4 of V(G) = 5) and `calculate_gpa` (3 of V(G) = 4); the remaining path of each is infeasible.
- **Statement and branch coverage of the whole code base:** not yet measured (see 8.4).

### 8.4 Gaps and Next Steps

1. Run the nine manual tests MT-01 to MT-06 and MT-08 to MT-10, and record actual results, date and tester.
2. Add automated tests for the untested invalid transitions in section 3.4: saving or submitting while Published; publishing or sending back a Published offering; enrolling while Submitted (confirm the intended behaviour in the SRS first).
3. Fix BUG-02 (CSRF) and BUG-03 (open redirect), each with a test, before the system is used anywhere other than a local demo.
4. Measure statement and branch coverage with `pytest-cov` and add the figures to section 8.3.
5. Insert the pytest screenshot (section 5.2) and fill in names and the browser version.

### 8.5 Recommendation

The system meets all of its functional requirements and is ready to be demonstrated. Before any real deployment, BUG-02 and BUG-03 should be fixed and demo mode switched off.

### 8.6 Sign-off

| Role | Name | Signature | Date |
|---|---|---|---|
| Test lead | | | |
| Instructor | | | |

---

## Appendix A: Running the Tests

```bash
pip install -r requirements.txt
pytest -v                          # all 167 tests
pytest -v tests/test_grading.py    # unit tests only
pytest -v -k transcript            # tests whose name contains "transcript"
```

Each test creates its own temporary database, so the tests never change `app.db` and can run while the app is running.
