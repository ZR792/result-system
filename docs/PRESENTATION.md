# Presentation Content: Student Result Management System (SRMS)

Slide-by-slide content for a group presentation in the Software Verification and Validation course. Each slide has the text to put on the slide, a suggestion for a picture or diagram, and speaker notes (what to say, not for the slide).

**Plan:** 22 slides, about 18–20 minutes plus a live demo and questions.

| Part | Presenter | Slides | Topic | Time |
|---|---|---|---|---|
| 1 | Member 1 | 1–7 | Introduction, the system, tech stack | about 6 min |
| 2 | Member 2 | 8–14 | How SVV was applied (test design) | about 7 min |
| 3 | Member 3 | 15–22 | Results, findings, demo, conclusion | about 7 min + demo |

All numbers come from [TESTING_PROFILE.md](TESTING_PROFILE.md) and [SRS.md](SRS.md) (run of 15 December 2026). If you add tests or fix bugs before presenting, update the numbers on slides 15, 16, 18 and 19.

---

## Part 1 — Member 1: Introduction and the System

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

### Slide 2: Agenda

**On the slide:**
1. Problem and objectives
2. The system: users, features, business rules
3. Tech stack and architecture
4. How we applied SVV: test plan and test design techniques
5. Test results, coverage and traceability
6. Defects we found
7. Live demo
8. Lessons learned and future work

**Speaker notes:** Say who presents which part.

---

### Slide 3: Problem and Objectives

**On the slide:**

*Problem*
- Calculating results by hand or in spreadsheets causes rounding mistakes, wrong grades and wrong GPAs.
- Results can be changed after they are announced.
- Students can see each other's data if access is not controlled.

*Objectives*
1. Build a web system that calculates totals, grades, GPA, CGPA and academic status automatically and correctly.
2. Control who can do what: admin, teacher and student see only their own pages and data.
3. Lock results once they are submitted and published.
4. **Main course objective:** verify and validate the system completely: every requirement has at least one passing test, and the work is documented in a testing profile.

**Speaker notes:** Stress the fourth objective: the system exists so that it can be tested properly. The course is about SVV, so the testing is the main deliverable, not the app.

---

### Slide 4: Why This Project?

**On the slide:**
- First proposal: **AI Resume Analyzer**, rejected.
  - AI output has no single exact expected result, so a test cannot say pass or fail.
- SRMS was chosen because **every rule has an exact expected output**:
  - total 84.5 → 85 → grade A
  - CGPA 1.99 → Probation; 2.00 → not Probation
- That makes it ideal for the SVV techniques of the course: boundary value analysis, equivalence partitioning, decision tables, state transitions and white-box testing.

**Speaker notes:** This is the "test oracle" problem: to test, you need to know the correct answer in advance. A grading system has a clear oracle; an AI system does not.

---

### Slide 5: Users and Main Features

**On the slide:** three columns.

| Admin | Teacher | Student |
|---|---|---|
| Manage students, teachers, courses | See only own courses | See only own published results |
| Create course offerings per semester | Enter quiz, assignment, midterm, final | GPA, CGPA, academic status |
| Enroll and remove students | Live total and grade preview | Printable transcript |
| Review, send back or publish results | Save draft or submit | Change password |

Extra: **demo mode**: one-click switching between demo accounts and a "Reset demo data" button, for presenting.

19 functional requirements (REQ-01 to REQ-19) and 8 non-functional requirements (NFR-01 to NFR-08), written in an IEEE 830-style SRS.

**Picture:** screenshots of the three dashboards side by side.

---

### Slide 6: Business Rules (the Heart of the System)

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

**Speaker notes:** Mention the rounding trap: Python's built-in `round(2.5)` gives 2 ("banker's rounding"), which would turn a 49.5 into a fail. We used Decimal half-up rounding and wrote a test for it. Every rule is a pure function in one file, `grading.py`, so it can be unit tested without the web app.

---

### Slide 7: Tech Stack and Architecture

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
- `templates/`: admin, teacher and student pages

**Picture:** a simple layered diagram: Browser → Flask routes (`app.py`) → business rules (`grading.py`) → database (SQLite).

**Speaker notes:** Keeping the rules separate from the web code was a design-for-testability decision (NFR-06 and NFR-08). About 1,000 lines of application code and about 900 lines of test code. Hand over to Member 2.

---

## Part 2 — Member 2: How We Applied SVV

### Slide 8: Verification vs. Validation

**On the slide:**

| | Verification | Validation |
|---|---|---|
| Question | "Are we building the product right?" | "Are we building the right product?" |
| Checks against | The specification (SRS) | The users' real needs |
| What we did | SRS review against the code, unit and integration tests, code inspection, white-box analysis | Use-case and system tests per role, the demo with real flows, manual browser tests |

- **The SRS is the test basis:** every test traces to a REQ, BR or NFR ID.

**Speaker notes:** Static testing (reviewing documents and code without running them) is also verification. We found 5 defects in the SRS itself this way (slide 19).

---

### Slide 9: Test Plan (IEEE 829)

**On the slide:**

| Level | What | How |
|---|---|---|
| Unit | `grading.py` functions | EP, BVA, decision table, basis paths |
| Integration | Routes + database + templates | Flask test client, fresh temporary database per test |
| System | Complete flows per role, demo mode | Automated use-case tests + manual browser tests |
| Security | Role checks, data isolation | Negative tests (403, 404, redirect to login) |
| Static | SRS vs. code | Review + an automated guard test |
| Non-functional | Performance, usability, portability | Timing, inspection, manual checks |

- **Exit criteria:** 100% of automated tests pass; every Must requirement has a passing test; no open High defect.
- **Main risks:** rounding at x.5; hiding buttons mistaken for security; demo mode left on; SRS and code drifting apart.

**Speaker notes:** Each automated test creates its own temporary database, so tests are independent and can run in any order.

---

### Slide 10: Equivalence Partitioning

**On the slide:** split each input into classes that behave the same and test one value from each.

| Input | Valid class | Invalid classes |
|---|---|---|
| Midterm mark | 0–30 (decimals allowed) | < 0, > 30, text, empty, NaN/Infinity |
| Credit hours | 1–4 | < 1, > 4, text |
| Semester | "Spring/Summer/Fall YYYY" | "Autumn 2026", "Fall 26", "2026", "Fall2026", empty |
| Login | Right email + password | Wrong password, unknown email |

**Example:** "abc", "", "nan" and "inf" all give the message **"Enter a number"**.

**Speaker notes:** 11 inputs were partitioned (testing profile section 3.1). Invalid classes are tested one at a time so that a failure points to one cause.

---

### Slide 11: Boundary Value Analysis

**On the slide:**
- Bugs hide at the edges, so we test **on** each boundary and **just outside** it.
- Grading scale: both ends of all 11 bands = **22 boundary values**, e.g. 49 → F, 50 → D, 84 → A-, 85 → A.
- Components: quiz −0.5 ✗, 0 ✓, 10 ✓, 10.5 ✗; final −1 ✗, 0 ✓, 50 ✓, 51 ✗.
- Rounding: 84.4 → 84 (A-), **84.5 → 85 (A)**; 49.4 → 49 (F), **49.5 → 50 (D)**.
- Other fields: credit hours 0/1/4/5; semester 0/1/8/9; password 7 vs 8 characters; CGPA 1.99 vs 2.00.

**Picture:** a number line 0–100 with the band edges marked, highlighting 49|50 and 84|85.

**Speaker notes:** The demo data contains these boundary totals on purpose (49, 50, 84, 85, 100), so they can be shown live.

---

### Slide 12: Decision Table Testing

**On the slide:** BR-06 academic status.

| | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| CGPA ≥ 2.00 | Y | Y | N | N |
| Any F this semester | N | Y | N | Y |
| **Status** | Good Standing | Warning | Probation | Probation |
| Test data | 2.00, no F | 2.00, F | 1.99, no F | 1.99, F |

- All 4 rules tested (TC-36 to TC-39), with the condition tested exactly on its boundary (2.00 / 1.99).
- A second decision table covers marks submission: valid or invalid values × Save or Submit × complete or incomplete marks → 4 rules, all tested.

**Speaker notes:** Decision tables make sure every combination of conditions is considered, including R4, where the probation rule takes priority over the warning rule.

---

### Slide 13: State Transition Testing

**On the slide:** result lifecycle (BR-07).

**Picture:** the state diagram from the testing profile (section 3.4): Draft → Submitted (teacher submits, all marks complete); Submitted → Draft (admin sends back); Submitted → Published (admin publishes); Published locked.

- **All 5 valid transitions tested** → 100% transition coverage.
- Invalid events tested: publishing a Draft, sending back a Draft, editing after Submit, enrolling after Publish → correct error messages.
- **Gap found:** 5 of the 9 invalid state/event combinations are not tested yet, and the SRS does not say whether enrolling while Submitted should be allowed.

**Speaker notes:** The state table (every state × every event) is how we found the gap. This is an honest finding, not a failure: it is listed as a next step.

---

### Slide 14: White-Box Testing: Control Flow Graphs and Cyclomatic Complexity

**On the slide:** V(G) = E − N + 2 = number of decisions + 1.

| Function | Nodes | Edges | V(G) | Feasible paths tested | Infeasible |
|---|---|---|---|---|---|
| `get_grade(total)` | 9 | 12 | **5** | 4 of 4 | 1 (P5) |
| `calculate_gpa(courses)` | 9 | 11 | **4** | 3 of 3 | 1 (P4) |

- **Finding:** in `get_grade`, the last line `return "F", 0.00` can **never run**. The range check guarantees total ≥ 0 and the last grade band starts at 0, so the loop always returns earlier. This is unreachable code, logged as **BUG-04**.
- `calculate_gpa`: 100% statement and branch coverage of the function.

**Picture:** the two control flow graphs from the testing profile (section 3.5).

**Speaker notes:** Explain one path, e.g. P2 of get_grade: N1 → N3 → N4 for total 101 raises "Total must be between 0 and 100". Basis-path analysis found a defect that black-box testing never could, because no input reaches that line. Hand over to Member 3.

---

## Part 3 — Member 3: Results, Findings and Demo

### Slide 15: Test Automation

**On the slide:**

| Suite | Level | Tests | Passed |
|---|---|---|---|
| `test_grading.py` | Unit | 70 | 70 |
| `test_app.py` | Integration and system | 82 | 82 |
| `test_demo.py` | Demo mode | 15 | 15 |
| **Total** | | **167** | **167 (100%)** |

- 110 documented test cases (TC-01 to TC-110) + 10 manual test cases (MT-01 to MT-10).
- Every test case records: requirement, technique, input, expected result, actual result, status.
- Example: **TC-80**: one row with midterm 31 → "Midterm marks must be between 0 and 30" and "Some marks are invalid… nothing was saved." → no marks stored → **Pass**.

**Picture:** screenshot of the terminal showing `167 passed`.

**Speaker notes:** PyTest counts each parametrized value separately, which is why 110 test cases give 167 PyTest tests. The full suite runs in a few seconds.

---

### Slide 16: Requirements Traceability Matrix

**On the slide:**
- **19 / 19 functional requirements** have at least one passing automated test.
- All 7 business rules are covered at their boundaries.
- All 33 validation messages in SRS section 7 are asserted by tests.
- **Guard test:** `test_srs_section7_messages_exist_in_code` fails if the SRS lists a message that the code no longer produces, so documents and code cannot drift apart unnoticed.

| Req. | Test cases | Technique | Result |
|---|---|---|---|
| REQ-03 Students | TC-47 to TC-53 | BVA, EP | Pass |
| REQ-09 Validate marks | TC-14 to TC-23, TC-80 | BVA, EP | Pass |
| REQ-12 Status | TC-36 to TC-39, TC-87 | Decision table | Pass |
| REQ-13 Lifecycle | TC-81 to TC-86 | State transition | Pass |
| REQ-16 Role checks | TC-44, TC-45, TC-93 | Security | Pass |

*(sample rows; the full matrix is in section 7 of the testing profile)*

---

### Slide 17: Security and Non-Functional Testing

**On the slide:**

*Security (negative tests)*
- Page opened without login → redirected to login
- Wrong role (5 combinations) → **403 Access denied**
- Teacher opens another teacher's course → 403
- Student sees only their own results
- Demo mode switched off → demo pages return 404

*Non-functional*

| NFR | Result |
|---|---|
| NFR-05 Performance (< 2 s) | **Pass:** slowest median 61.7 ms, slowest single request 236.9 ms |
| NFR-02 Data integrity | Pass: duplicates rejected (email, roll no., course code, offering) |
| NFR-03 Reliability | Pass: nothing saved if any mark is invalid |
| NFR-06 Maintainability | Pass: all rules in one module with no web code |
| NFR-01 Security | **Partly met:** see BUG-02 and BUG-03 |
| NFR-04 Usability, NFR-07 Portability | Manual tests still to run |

**Speaker notes:** 5 of 8 NFRs are fully verified. We report "partly met" honestly instead of claiming everything passed.

---

### Slide 18: Defects Found (Main Findings)

**On the slide:**

| ID | Found by | Defect | Severity | Status |
|---|---|---|---|---|
| BUG-01 | Manual run | `seed.py` crashed while the app was running (file locked) | Medium | **Fixed** |
| BUG-02 | Exploratory security test | No CSRF protection: another website can make a logged-in admin publish results | Medium | Open |
| BUG-03 | Exploratory security test | Open redirect after Publish (redirects to the Referer header) | Low | Open |
| BUG-04 | White-box analysis | Unreachable line in `get_grade` | Trivial | Open |
| BUG-05 | Review | Results review sorts semesters alphabetically, not by date | Low | Open |
| BUG-06 | Code inspection | Default secret key and debug mode | Low | Open |

- **12 defects in total:** 6 in the code, 5 in the SRS, 1 in a test. 7 are closed.

**Speaker notes:** BUG-02 is the most important finding. All 167 tests passed, yet the system still had a security weakness: passing tests only prove what you tested. It was found by exploratory testing, outside the planned test cases. Each technique found different kinds of bugs.

---

### Slide 19: Static Testing: Defects in the Documents

**On the slide:** reviewing the SRS against the code found 5 documentation defects, all fixed:
- **DOC-01:** the error-message table had 17 rows; the code produces 32 messages (now 33 with demo mode).
- **DOC-02:** BR-04 said an empty semester "has no GPA", but the function returns 0.00.
- **DOC-03:** REQ-04 and REQ-05 left out delete behaviour.
- **DOC-04, DOC-05:** wrong alert colours and a wrong section reference.

Also 1 test-ware defect (TW-01): a test failed for the wrong reason (database error) and was corrected.

**Speaker notes:** Defects in requirements are the cheapest to fix and the most expensive to miss. Tests can be wrong too; TW-01 shows why a failing test must be checked, not just made to pass.

---

### Slide 20: Live Demo (about 5 minutes)

**On the slide:** the steps, as a checklist.
1. Reset demo data.
2. **Teacher (Mr. Bilal):** type 31 in a Midterm box → rejected, nothing saved. Fill the rows → Submit.
3. **Admin:** dashboard shows results waiting → open → **Publish**.
4. **Student Hamza:** total 49 = F, CGPA above 2.00 → **Warning**.
5. **Student Areeba:** CGPA below 2.00 → **Probation**.
6. **Security:** as a student, open `/admin` → **403 Access denied**.
7. Terminal: `pytest -v` → **167 passed**.

**Speaker notes:** Use the demo panel in the sidebar to switch users; no logging out. Start the app beforehand with `python app.py` and open http://127.0.0.1:5000. Keep screenshots ready in case the demo fails. Each step demonstrates a technique: step 2 is BVA, steps 4–5 the decision table, step 3 the state transition, step 6 the security tests.

---

### Slide 21: Lessons Learned

**On the slide:**
1. **Testability is designed in:** keeping the business rules in a pure module made exact unit testing possible.
2. **Each technique finds different bugs:** BVA found rounding risks, white-box found unreachable code, exploratory testing found CSRF, reviews found SRS gaps.
3. **100% passing tests ≠ bug-free:** 167/167 passed and the system still had a CSRF weakness.
4. **Keep documents and code in sync:** traceability IDs and the guard test stopped the SRS from drifting.
5. **Watch for language traps:** Python's `round()` uses banker's rounding and would have given wrong grades at x.5.

---

### Slide 22: Conclusion, Future Work, Questions

**On the slide:**

*Conclusion*
- All 19 functional requirements and all 7 business rules verified; 167 / 167 automated tests pass.
- Ready to demonstrate; before real use, fix BUG-02 and BUG-03 and switch demo mode off.

*Future work*
- Add CSRF protection and fix the open redirect, each with a test.
- Test the 5 untested invalid state combinations.
- Measure code coverage with pytest-cov.
- Run the remaining manual tests (printing, dark theme, mobile view, other browsers and OS).

**Thank you. Questions?**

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
