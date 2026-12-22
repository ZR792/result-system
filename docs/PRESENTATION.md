# Presentation Content: Student Result Management System (SRMS)

Slide-by-slide content for a group presentation in the Software Verification and Validation course. Each slide has the text to put on the slide, a suggestion for a picture or diagram, and speaker notes (what to say, not for the slide).

**Plan:** 15 slides: a title slide, a table of contents, 4 slides per member, and a thank-you slide. About 15 minutes plus the live demo and questions.

| Slide | Presenter | Topic | Time |
|---|---|---|---|
| 1–2 | Member 1 | Title, table of contents | 1 min |
| 3–6 | Member 1 | Introduction, the system, tech stack | about 5 min |
| 7–10 | Member 2 | How SVV was applied (test design) | about 5 min |
| 11–14 | Member 3 | Results, findings, lessons learned, demo | about 5 min + demo |
| 15 | All | Thank you and questions | |

All numbers come from [TESTING_PROFILE.md](TESTING_PROFILE.md) and [SRS.md](SRS.md) (run of 15 December 2026). If you add tests or fix bugs before presenting, update the numbers on slides 11–13.

---

## Opening

### Slide 1: Title

**On the slide:**
- Student Result Management System (SRMS)
- A testing profile for a Flask web application
- Software Verification and Validation, BS Software Engineering
- Sindh Madressatul Islam University
- Group members: ______, ______, ______
- Submitted to: ______

**Picture:** university logo; a screenshot of the login page on the right.

**Speaker notes:** Introduce the group and say in one sentence what the project is: "We built a result management system and then verified and validated it against its own requirements specification."

---

### Slide 2: Table of Contents

**On the slide:**

| | Topic | Presenter |
|---|---|---|
| 1 | Problem, objectives and why this project | Member 1 |
| 2 | The system: users, features, business rules | Member 1 |
| 3 | Tech stack and architecture | Member 1 |
| 4 | SVV approach and test plan | Member 2 |
| 5 | Test design: EP, BVA, decision tables, state transitions | Member 2 |
| 6 | White-box testing: control flow and cyclomatic complexity | Member 2 |
| 7 | Test results and traceability | Member 3 |
| 8 | Security and non-functional testing | Member 3 |
| 9 | Defects found | Member 3 |
| 10 | Lessons learned, conclusion and live demo | Member 3 |

---

## Member 1: Introduction and the System

### Slide 3: Problem, Objectives and Why This Project

**On the slide:**

*Problem*
- Calculating results by hand or in spreadsheets causes rounding mistakes, wrong grades and wrong GPAs.
- Results can be changed after they are announced, and students can see each other's data if access is not controlled.

*Objectives*
1. Calculate totals, grades, GPA, CGPA and academic status automatically and correctly.
2. Let admin, teacher and student see only their own pages and data.
3. Lock results once they are submitted and published.
4. **Main course objective:** verify and validate the system completely, with every requirement covered by at least one passing test, documented in a testing profile.

*Why this project?*
- Our first proposal, an **AI Resume Analyzer**, was rejected: AI output has no single exact expected result, so a test cannot say pass or fail.
- In SRMS **every rule has an exact expected output** (total 84.5 → 85 → grade A; CGPA 1.99 → Probation), which suits every SVV technique in the course.

**Speaker notes:** Stress the fourth objective: the system exists so that it can be tested properly; the testing is the main deliverable. The AI proposal failed because of the "test oracle" problem: to test, you must know the correct answer in advance.

---

### Slide 4: Users and Main Features

**On the slide:** three columns.

| Admin | Teacher | Student |
|---|---|---|
| Manage students, teachers, courses | See only own courses | See only own published results |
| Create course offerings per semester | Enter quiz, assignment, midterm, final | GPA, CGPA, academic status |
| Enroll and remove students | Live total and grade preview | Printable transcript |
| Review, send back or publish results | Save draft or submit | Change password |

- **Demo mode:** one-click switching between demo accounts and a "Reset demo data" button, for presenting.
- Specified in an IEEE 830-style SRS: **19 functional requirements** (REQ-01 to REQ-19) and **8 non-functional requirements** (NFR-01 to NFR-08).

**Picture:** screenshots of the three dashboards side by side.

---

### Slide 5: Business Rules (the Heart of the System)

**On the slide:**

| Rule | What it says |
|---|---|
| BR-01 Components | Quiz 0–10, Assignment 0–10, Midterm 0–30, Final 0–50 |
| BR-02 Total | Sum of the four, rounded half up (84.5 → 85, 49.5 → 50) |
| BR-03 Grade | 11 bands: A (85–100, 4.00) … D (50–54, 1.00), F (0–49, 0.00) |
| BR-04 GPA | Σ(grade points × credit hours) / Σ credit hours |
| BR-05 CGPA | Same formula over all published semesters |
| BR-06 Status | CGPA < 2.00 → Probation; else any F → Warning; else Good Standing |
| BR-07 Lifecycle | Draft → Submitted → Published |

**Picture:** the grading scale as a coloured bar from 0 to 100.

**Speaker notes:** Mention the rounding trap: Python's built-in `round(2.5)` gives 2 ("banker's rounding"), which would turn a 49.5 into a fail. We used Decimal half-up rounding and wrote a test for it.

---

### Slide 6: Tech Stack and Architecture

**On the slide:**

| Layer | Technology |
|---|---|
| Language | Python 3.13 |
| Web framework | Flask 3.1 |
| Database | SQLite through Flask-SQLAlchemy (SQLAlchemy 2.1) |
| Login and sessions | Flask-Login; passwords hashed with Werkzeug |
| User interface | Jinja2 templates, Bootstrap 5.3, Bootstrap Icons; light and dark theme |
| Testing | PyTest 9.2 with the Flask test client |
| Version control | Git and GitHub |

*Architecture*
- `grading.py`: all business rules, no web code → unit tests
- `app.py`: routes, role checks, validation, result lifecycle → integration tests
- `models.py`: 6 tables (users, students, courses, offerings, enrollments, marks)

**Picture:** a layered diagram: Browser → Flask routes (`app.py`) → business rules (`grading.py`) → database (SQLite).

**Speaker notes:** Keeping the rules separate from the web code was a design-for-testability decision (NFR-06, NFR-08). About 1,000 lines of application code and 900 lines of test code. Hand over to Member 2.

---

## Member 2: How We Applied SVV

### Slide 7: SVV Approach and Test Plan

**On the slide:**

| | Verification | Validation |
|---|---|---|
| Question | "Are we building the product right?" | "Are we building the right product?" |
| What we did | SRS review against the code, unit and integration tests, code inspection, white-box analysis | Use-case tests per role, demo with real flows, manual browser tests |

*Test levels (IEEE 829 test plan)*

| Level | What | How |
|---|---|---|
| Unit | `grading.py` functions | EP, BVA, decision table, basis paths |
| Integration / system | Routes + database + pages, full flows per role | Flask test client, fresh temporary database per test |
| Security | Role checks, data isolation | Negative tests (403, 404, redirect to login) |
| Static | SRS vs. code | Review + an automated guard test |
| Non-functional | Performance, usability, portability | Timing, inspection, manual checks |

- **The SRS is the test basis:** every test traces to a REQ, BR or NFR ID.
- **Exit criteria:** 100% of automated tests pass; every Must requirement has a passing test; no open High defect.

**Speaker notes:** Each automated test creates its own temporary database, so tests are independent. Main risks we planned for: rounding at x.5, hidden buttons mistaken for security, demo mode left on, and the SRS and code drifting apart.

---

### Slide 8: Black-Box Testing: Equivalence Partitioning and Boundary Value Analysis

**On the slide:**

*Equivalence partitioning:* split each input into classes that behave the same and test one value from each.

| Input | Valid class | Invalid classes |
|---|---|---|
| Midterm mark | 0–30 (decimals allowed) | < 0, > 30, text, empty, NaN/Infinity |
| Credit hours | 1–4 | < 1, > 4, text |
| Semester | "Spring/Summer/Fall YYYY" | "Autumn 2026", "Fall 26", "2026", empty |

*Boundary value analysis:* test on each boundary and just outside it.
- Grading scale: both ends of all 11 bands = **22 boundary values** (49 → F, 50 → D, 84 → A-, 85 → A).
- Components: quiz −0.5 ✗, 0 ✓, 10 ✓, 10.5 ✗.
- Rounding: 84.4 → 84 (A-), **84.5 → 85 (A)**; 49.4 → 49 (F), **49.5 → 50 (D)**.
- Also: credit hours 0/1/4/5, semester 0/1/8/9, password 7 vs 8 characters, CGPA 1.99 vs 2.00.

**Picture:** a number line 0–100 with the band edges marked, highlighting 49|50 and 84|85.

**Speaker notes:** 11 inputs were partitioned. Invalid classes are tested one at a time so that a failure points to one cause. The demo data contains boundary totals on purpose (49, 50, 84, 85, 100).

---

### Slide 9: Decision Tables and State Transitions

**On the slide:**

*Decision table: BR-06 academic status*

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| CGPA ≥ 2.00 | Y | Y | N | N |
| Any F this semester | N | Y | N | Y |
| **Status** | Good Standing | Warning | Probation | Probation |

- All 4 rules tested, exactly on the boundary (2.00 / 1.99). A second table (marks submission) has 4 rules, all tested.

*State transitions: result lifecycle (BR-07)*
- **All 5 valid transitions tested** → 100% transition coverage.
- Invalid events tested: publishing a Draft, sending back a Draft, editing after Submit, enrolling after Publish.
- **Gap found:** 5 of 9 invalid state/event combinations are not tested yet; the SRS does not say whether enrolling while Submitted is allowed.

**Picture:** the state diagram (`tools/md2docx/diagrams/br07-states.png`): Draft → Submitted → Published, with Send back from Submitted to Draft.

**Speaker notes:** In R4 the probation rule takes priority over the warning rule; the decision table makes sure that combination is not forgotten. The state table (every state × every event) is how we found the gap; it is listed as a next step.

---

### Slide 10: White-Box Testing: Control Flow Graphs and Cyclomatic Complexity

**On the slide:** V(G) = E − N + 2 = number of decisions + 1.

| Function | Nodes | Edges | V(G) | Feasible paths tested | Infeasible |
|---|---|---|---|---|---|
| `get_grade(total)` | 9 | 12 | **5** | 4 of 4 | 1 |
| `calculate_gpa(courses)` | 9 | 11 | **4** | 3 of 3 | 1 |

- **Finding:** in `get_grade`, the last line `return "F", 0.00` can **never run**. The range check guarantees total ≥ 0 and the last band starts at 0, so the loop always returns earlier. This is unreachable code, logged as **BUG-04**.
- `calculate_gpa`: 100% statement and branch coverage of the function.

**Picture:** the two control flow graphs (`tools/md2docx/diagrams/cfg-get-grade.png`, `cfg-calculate-gpa.png`).

**Speaker notes:** Walk through one path, e.g. N1 → N3 → N4 for total 101, which raises "Total must be between 0 and 100". Basis-path analysis found a defect that black-box testing never could, because no input reaches that line. Hand over to Member 3.

---

## Member 3: Results and Findings

### Slide 11: Test Results and Traceability

**On the slide:**

| Suite | Level | Tests | Passed |
|---|---|---|---|
| `test_grading.py` | Unit | 70 | 70 |
| `test_app.py` | Integration and system | 82 | 82 |
| `test_demo.py` | Demo mode | 15 | 15 |
| **Total** | | **167** | **167 (100%)** |

- 110 documented test cases (TC-01 to TC-110) + 10 manual test cases; each records requirement, technique, input, expected and actual result, status.
- **Traceability:** 19 / 19 functional requirements and all 7 business rules have passing tests; all 33 validation messages in SRS section 7 are asserted.
- **Guard test:** fails if the SRS lists a message the code no longer produces, so documents and code cannot drift apart unnoticed.

**Picture:** screenshot of the terminal showing `167 passed`.

**Speaker notes:** PyTest counts each parametrized value separately, which is why 110 test cases give 167 tests. Example test case TC-80: midterm 31 in one row → "Midterm marks must be between 0 and 30", nothing saved → Pass. The full suite runs in a few seconds.

---

### Slide 12: Security and Non-Functional Testing

**On the slide:**

*Security (negative tests), all passing*
- Page opened without login → redirected to login
- Wrong role (5 combinations) → **403 Access denied**
- Teacher opens another teacher's course → 403
- Student sees only their own results
- Demo mode switched off → demo pages return 404

*Non-functional*

| NFR | Result |
|---|---|
| NFR-05 Performance (< 2 s) | **Pass:** slowest median 61.7 ms, slowest request 236.9 ms |
| NFR-02 Data integrity | Pass: duplicates rejected |
| NFR-03 Reliability | Pass: nothing saved if any mark is invalid |
| NFR-06 Maintainability, NFR-08 Testability | Pass |
| NFR-01 Security | **Partly met** (BUG-02, BUG-03) |
| NFR-04 Usability, NFR-07 Portability | Manual tests still to run |

**Speaker notes:** 5 of 8 NFRs are fully verified. We report "partly met" honestly instead of claiming everything passed.

---

### Slide 13: Defects Found

**On the slide:**

| ID | Found by | Defect | Severity | Status |
|---|---|---|---|---|
| BUG-01 | Manual run | `seed.py` crashed while the app was running | Medium | **Fixed** |
| BUG-02 | Exploratory security test | No CSRF protection: another website can make a logged-in admin publish results | Medium | Open |
| BUG-03 | Exploratory security test | Open redirect after Publish | Low | Open |
| BUG-04 | White-box analysis | Unreachable line in `get_grade` | Trivial | Open |
| BUG-05 | Review | Results review sorts semesters alphabetically | Low | Open |
| BUG-06 | Code inspection | Default secret key and debug mode | Low | Open |

- **Static testing of the SRS** found 5 documentation defects, all fixed (e.g. the error-message table listed 17 messages; the code produces 32).
- **12 defects in total:** 6 code, 5 documentation, 1 test-ware. 7 closed.

**Speaker notes:** BUG-02 is the most important finding: all 167 tests passed, yet the system still had a security weakness, found by exploratory testing outside the planned test cases. The test-ware defect (TW-01) was a test that failed for the wrong reason, which shows tests can be wrong too.

---

### Slide 14: Lessons Learned, Conclusion and Live Demo

**On the slide:**

*Lessons learned*
1. **Testability is designed in:** pure business-rule functions made exact unit testing possible.
2. **Each technique finds different bugs:** BVA found rounding risks, white-box found unreachable code, exploratory testing found CSRF, reviews found SRS gaps.
3. **100% passing tests ≠ bug-free.**
4. **Keep documents and code in sync** with traceability IDs.

*Conclusion*
- All 19 functional requirements and 7 business rules verified; 167 / 167 tests pass.
- **Future work:** CSRF protection, the 5 untested state combinations, code coverage with pytest-cov, the remaining manual tests.

*Live demo:* teacher → admin → students → security → `pytest`

**Speaker notes:** Run the demo after this slide (about 5 minutes). Start the app beforehand with `python app.py` and open http://127.0.0.1:5000. Switch users with the demo panel in the sidebar; no logging out. Keep screenshots ready in case the demo fails.
1. Click **Reset demo data**.
2. **Teacher (Mr. Bilal):** type 31 in a Midterm box → rejected, nothing saved (BVA). Fill the rows → Submit.
3. **Admin:** results are waiting → open → **Publish** (state transition).
4. **Student Hamza:** total 49 = F, CGPA above 2.00 → **Warning** (decision table).
5. **Student Areeba:** CGPA below 2.00 → **Probation**.
6. **Security:** as a student, open `/admin` → **403 Access denied**.
7. Terminal: `pytest -v` → **167 passed**.

---

## Closing

### Slide 15: Thank You

**On the slide:**
- Thank you
- Questions?
- Group member names; GitHub repository link (optional)

---

## Likely Questions and Answers

| Question | Answer |
|---|---|
| What is the difference between verification and validation? | Verification: built right, checked against the SRS. Validation: right product, checked against users' needs. |
| Why not use Python's `round()`? | It uses banker's rounding: `round(2.5)` is 2, so 49.5 would become 49 (F) instead of 50 (D). We use Decimal half-up. |
| How did you calculate cyclomatic complexity? | V(G) = E − N + 2. For `get_grade`: 12 − 9 + 2 = 5, which is also 4 decisions + 1. |
| What is an infeasible path? | A path in the graph that no input can follow. In `get_grade` the loop can never finish without returning, so its last line is unreachable. |
| If all tests pass, why are there open bugs? | Tests only check what they were designed to check. CSRF was outside the planned tests and was found by exploratory testing. |
| Why are tests independent? | Each test creates its own temporary SQLite database, so order does not matter and `app.db` is never touched. |
| How do you know every requirement is tested? | The RTM maps each REQ, BR and NFR ID to test case IDs; each test case names its requirement. |
| How does a teacher's mistake not corrupt data? | Marks entry is all-or-nothing: if any value is invalid, nothing is saved and the typed values are shown again with per-row errors. |
| Can a student see another student's results? | No. Results are read for the logged-in student only and checked on the server (TC-87, TC-91). |
| What is demo mode, and is it safe? | It lets presenters switch accounts without passwords. It is off by default and its pages return 404 when off (TC-97 to TC-99). |
