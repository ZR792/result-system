# SRMS Progress Log

Tracks every change to the project and what is still to do. Add an entry with each change, newest first, and keep the status and to-do lists current.

## Current status

- **Automated tests:** 167, all passing (`pytest -v`)
- **SRS:** [SRS.md](SRS.md) is the working copy. The original Word file is now **out of date** (see To do).
- **Repository:** https://github.com/ZR792/result-system (private, branch `main`)
- **Requirements still tested manually:** REQ-15, printing from the browser only

## To do

- [ ] Write the **testing profile** document:
  - test plan
  - test design: EP, BVA, decision table, state transition diagram, and a control flow graph with cyclomatic complexity for `get_grade` / `calculate_gpa`
  - test cases with expected / actual / status
  - bug log
  - RTM (start from SRS section 9)
  - pytest results screenshot
  - test summary report
- [ ] Fill in the SRS title page: university logo, instructor name, group member names
- [ ] Bring the SRS .docx up to date with SRS.md, or decide that SRS.md replaces it

## Change log

### 2026-12-15

- **Added demo mode (REQ-18, REQ-19):** one-click switching between 6 demo accounts from the login page and the sidebar, and a Reset demo data button. Off by default; `python app.py` turns it on, `SRMS_DEMO_MODE=0` turns it off; when off the demo routes return 404. `seed.py` now empties and refills the tables (`load_demo_data()`) instead of deleting `app.db`, so it works while the app runs. Added `tests/test_demo.py` (15 tests). Updated SRS (new section 3.7, 2.2, 2.5, 2.6, 4.1, 4.2, NFR-01, section 7, section 9, section 10), README, CLAUDE.md. Test count 167.
- **Redesigned the UI:** sidebar app shell with icons, top bar with user menu, light/dark theme toggle (remembered per browser; printing always uses light), soft cards, stat tiles, status pills, search filters on list pages, avatars, empty states, a split-screen login page, a sticky Save/Submit bar and grading-scale chips on marks entry, a results pipeline on the admin dashboard and GPA-by-semester bars for students. Routes, form field names and messages are unchanged; all 152 tests pass. Adds Bootstrap Icons and the Inter font from the jsDelivr CDN.

### 2026-12-14

- **Fixed small SRS and docs items:** SRS section 4.1 now lists all four alert colours (green, red, blue, yellow); the `grading.py` docstring points to SRS section 3.6; `docs/CLAUDE.md` names SRS.md as the working SRS, marks the .docx as the out-of-date original, and points to this progress log.
- **Added section 7 error message tests (6):** course code and title required, roll number required, wrong current password, send back a draft, a blank quiz box in a partly filled row; tightened three tests to check the exact wording of the offering semester, blank-field and "Some marks are invalid" messages. Added `test_srs_section7_messages_exist_in_code`, which fails if section 7 lists a message the code no longer produces. Every section 7 message is now asserted. Test count 152.
- **Added teacher add/edit tests (10):** new teacher can log in (email stored lower-case); add validation for name, email format, duplicate email, missing and 7-character password; edit with blank password keeps it; admin changes a password; edit to another user's email is rejected; edit URL for a non-teacher gives 404. Updated SRS section 9 (REQ-05) and the test count to 146.
- **Added REQ-03 tests (9):** semester boundaries (0, 1, 8, 9, x, empty), editing a student with a blank password keeps the old one, deleting a student with published results is blocked, deleting one without removes the user and enrollments. Updated SRS section 9 and the test count to 136.
- **Added REQ-05 tests (10):** create offering, duplicate offering, semester format (5 invalid values), course and teacher required, delete assigned teacher (blocked), delete free teacher. REQ-05 has no manual-only tests left. Updated SRS section 9 and the test count to 127. Created this progress file.
- **Added REQ-15 transcript tests (6):** student view, hidden before publishing, semester order and CGPA across semesters, admin view of any student, 404 for an unknown student, 403 for a student opening the admin URL. Printing stays a manual test. Test count 117.
- **Added REQ-06 enrollment tests (6):** enroll, none selected, no duplicate enrollment, remove, enroll and remove locked after publishing. Test count 111.
- **Added offering and course delete tests (3):** delete an empty offering, block deleting an offering with students, deleting a course removes its empty offerings. Test count 105.
- **Updated REQ-04 and REQ-05** to match the code: deleting a course deletes its empty offerings; offerings can be deleted (not with students) but not edited; teachers have name, email and password.
- **Removed the Co-Authored-By line** from all commits and force-pushed the rewritten history.
- **Clarified BR-04:** a semester with no published courses is not shown and has no GPA; the calculation returns 0.00 for an empty list.
- **Added the missing error messages to SRS section 7** (17 → 32 rows), each checked against the code.
- **Converted the SRS** from Word to Markdown ([SRS.md](SRS.md)).
- **Created the GitHub repository** and pushed the project. Added `.gitignore` (`app.db`, caches).
