# SRMS Progress Log

Tracks every change to the project and what is still to do. Add an entry with each change, newest first, and keep the status and to-do lists current.

## Current status

- **Automated tests:** 167, all passing (`pytest -v`)
- **SRS:** [SRS.md](SRS.md) is the working copy. The original Word file is now **out of date** (see To do).
- **Live site:** https://result-system-s3ex.onrender.com (Render free plan; sleeps after 15 minutes idle, data resets to the demo data on restart)
- **Repository:** https://github.com/ZR792/result-system (private, branch `main`)
- **Requirements still tested manually:** REQ-15, printing from the browser only

## To do

- [ ] Finish the **testing profile** ([TESTING_PROFILE.md](TESTING_PROFILE.md), v0.1 draft):
  - run manual tests MT-01 to MT-06 and MT-08 to MT-10, record actual results, date and tester
  - add the pytest screenshot (section 5.2), names, and the browser version
  - measure statement/branch coverage with pytest-cov (needs installing) and add it to section 8.3
  - add tests for the 5 untested rejected state combinations (section 3.4) and decide whether enrolling while Submitted is allowed
- [ ] Fix open defects from the testing profile, each with a test: BUG-02 no CSRF protection (Medium), BUG-03 open redirect via Referer (Low), BUG-05 Results review semester order (Low); decide on BUG-04 (unreachable line in `get_grade`) and BUG-06 (default secret key, debug mode)
- [ ] Fill in group member names on presentation slides 1 and 15, and update slides 11 and 13 if tests or bugs change
- [ ] Fill in the SRS title page: university logo, instructor name, group member names
- [ ] Decide whether the generated [SRS.docx](SRS.docx) replaces the original `SRS - Student Result Management System.docx`

## Change log

### 2026-12-23

- **Deployed the app on Render:** https://result-system-s3ex.onrender.com. Checked the live site: login page with Quick demo access, switching to admin opens the dashboard, a student opening /admin gets 403, styles load.

### 2026-12-22

- **Prepared the app for going online on Render:** added `wsgi.py` (server entry point: debug off, demo mode on unless `SRMS_DEMO_MODE=0`, demo data loaded automatically into an empty database), `render.yaml` (free web service, random `SECRET_KEY`, gunicorn) and gunicorn in `requirements.txt` (skipped on Windows). Deployment steps are in the README. On the live site BUG-06 does not apply (random secret key, no debug mode); it stays open for `python app.py`.
- **Made the PowerPoint file** [SRMS_Presentation.pptx](SRMS_Presentation.pptx): 15 slides in the app's indigo colours, with real screenshots of the app, the state diagram and control flow graph, a response-time chart, a defects chart and speaker notes. Built by `tools/pptx` (`shots.py` takes the screenshots, `build.js` builds the slides, `preview.ps1` saves slide images through PowerPoint).
- **Simplified the presentation:** kept 15 slides but cut technical detail (IDs, code names, long tables) and kept the slides to the project and the main testing points.
- **Shortened the presentation** to 15 slides: title, table of contents, 4 slides per member, thank you. Merged topics and moved the demo steps into the speaker notes of slide 14.
- **Added presentation content** ([PRESENTATION.md](PRESENTATION.md)): 22 slides split across 3 presenters (introduction and system; how SVV was applied; results, defects and demo), with slide text, picture suggestions, speaker notes, a demo checklist and likely questions with answers. Numbers match the testing profile run of 15 December 2026.

### 2026-12-15

- **Added Word versions of the SRS and testing profile:** [SRS.docx](SRS.docx) (18 pages) and [TESTING_PROFILE.docx](TESTING_PROFILE.docx) (34 pages), generated from the Markdown by `tools/md2docx` with a cover page, a clickable table of contents, page numbers, formatted tables, and the three Mermaid diagrams drawn as pictures. Regenerate after editing the .md files (see `docs/CLAUDE.md`). PDF export through Word hangs on this machine, so no PDFs are made.
- **Started the testing profile** ([TESTING_PROFILE.md](TESTING_PROFILE.md), v0.1): test plan, EP/BVA tables, two decision tables, state transition diagram and state table, control flow graphs with cyclomatic complexity for `get_grade` (V(G) = 5) and `calculate_gpa` (V(G) = 4), 110 automated test cases (TC-01 to TC-110) and 10 manual ones, execution results, NFR-05 timings, defect log, RTM and summary report. Found and logged 5 open code defects: BUG-02 CSRF, BUG-03 open redirect, BUG-04 unreachable code, BUG-05 Results review order, BUG-06 secret key/debug.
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
