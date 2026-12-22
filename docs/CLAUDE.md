# CLAUDE.md: Student Result Management System (SRMS)

## What this project is

A university group project for the **Software Verification and Validation (SVV)** course, BS Software Engineering, Sindh Madressatul Islam University. The instructor asked for a system plus a full **testing profile** of it. This system replaced our first proposal (an AI Resume Analyzer), which was rejected because AI output has no exact expected result to test against.

SRMS is a Flask web app with three roles:
- **Admin** manages students, teachers, courses and course offerings, enrolls students, and publishes results.
- **Teacher** enters marks for their own courses.
- **Student** views their own grades, GPA, CGPA, academic status and a printable transcript.

It was chosen because every rule has an exact expected output, which makes it ideal for boundary value analysis, equivalence partitioning, decision tables, state transition testing and white-box testing.

**The main documents:**
- **SRS:** `docs/SRS.md` is the working copy (IEEE 830 style). **The SRS is the contract.** Code, SRS and tests must stay in sync (see "Rules for changes"). `docs/SRS - Student Result Management System.docx` is the original Word version (v1.0, 13 pages); it has not been updated since the conversion to Markdown.
- **Progress log:** `docs/PROGRESS.md` records every change and the to-do list. Update it with each change.
- **Word copies:** `docs/SRS.docx` and `docs/TESTING_PROFILE.docx` are generated from the .md files; never edit them by hand. After changing either .md, regenerate:
  `cd tools/md2docx && npm install && node md2docx.js && powershell -ExecutionPolicy Bypass -File update.ps1`
  (`update.ps1` fills in the table of contents through Microsoft Word). If a Mermaid diagram changes, edit `diagrams.py` too, then run `python diagrams.py && python render.py` (uses Edge to make the PNGs).
- **Presentation:** `docs/SRMS_Presentation.pptx` is generated from the content in `docs/PRESENTATION.md`; change both together. Rebuild: `cd tools/pptx && npm install && python shots.py && node build.js` (`shots.py` needs Edge and internet for the CDN styles; `powershell -File preview.ps1 -OutDir <folder>` saves slide images to check the layout).
- **Testing profile:** `docs/TESTING_PROFILE.md` (v0.1 draft). Test case IDs TC-01 to TC-110 (automated) and MT-01 to MT-10 (manual); defects BUG-nn / DOC-nn / TW-nn. When tests are added or changed, update its section 4 (test cases), 5.1 (counts), 7 (RTM) and 8 (summary) as well as SRS section 9.

## Run it

```bash
pip install -r requirements.txt
python seed.py        # empties and refills app.db with demo data (works while the app runs)
python app.py         # http://127.0.0.1:5000 (debug mode, demo mode on; SRMS_DEMO_MODE=0 turns it off)
pytest -v             # 167 tests, all must pass
```

**Online:** `wsgi.py` is the server entry point (`gunicorn wsgi:app --workers 1`; debug off, demo mode on unless `SRMS_DEMO_MODE=0`, demo data loaded when the database has no students). `render.yaml` deploys it to Render's free plan; steps are in the README. Keep one worker: SQLite and the first-start seeding are not safe with several.

On Windows, use `py` instead of `python` if `python` is not recognised.

## Tech stack

- Python 3.10+ (developed and tested on 3.13)
- Flask 3, Flask-SQLAlchemy 3.1+ (SQLite file `app.db`), Flask-Login
- Werkzeug password hashing
- Jinja2 templates + Bootstrap 5.3 from the jsDelivr CDN (no build step, no npm)
- PyTest

## File map

```
app.py           create_app() factory, all routes (inside register_routes), role_required
                 decorator, form validation, student_record() (GPA/CGPA/status per semester),
                 apply_marks() (writes components and recalculates total/grade/points),
                 DEMO_ACCOUNTS + demo_switch/demo_reset routes, `initials` template filter
models.py        SQLAlchemy models: User, Student, Course, Offering, Enrollment, Mark
grading.py       ALL business rules as pure functions; NO Flask imports. Do not add web code here.
seed.py          load_demo_data(): drop_all/create_all + demo data (used by `python seed.py` and the demo reset)
templates/       base.html (sidebar app shell, top bar, theme toggle, demo panel, table search JS),
                 macros.html (status_badge, standing_badge, grade_tag, delete_button, flashes, empty, stat, search),
                 login, error (403/404), change_password,
                 admin/  dashboard, students, student_form, teachers, teacher_form, courses,
                         course_form, offerings, offering_detail, results
                 teacher/ dashboard, marks (has a JS live total/grade preview; server is authoritative)
                 student/ dashboard, results, transcript (print via window.print, .no-print class)
static/style.css design system: light/dark tokens on Bootstrap CSS variables, shell, pills, stat tiles, print styles
tests/test_grading.py  unit tests for grading.py (BVA, EP, decision table)
tests/test_app.py      integration/system tests via Flask test client (temp SQLite per test)
tests/test_demo.py     demo mode tests (REQ-18, REQ-19); fixture loads seed data into a temp DB
docs/            SRS.md (the working SRS), the original SRS .docx, PROGRESS.md (change log + to-do; update it with every change)
README.md        run instructions, demo accounts, a 5-minute demo script
```

## Architecture notes

- **Routes:** `create_app(test_config)` builds the app, creates the tables, and seeds a default admin if none exists. Routes are registered with `@app.route` inside `register_routes(app)`. Endpoint names are the function names (e.g. `url_for('teacher_marks', oid=1)`). There are no blueprints.
- **Access control:** `@role_required("admin")` etc. runs on the server. A user who is not logged in goes to `/login`; a wrong role gets `abort(403)`. Teachers get a 403 for offerings that aren't theirs. Never rely only on hiding buttons.
- **All-or-nothing marks entry:** `teacher_marks` validates every row first. If any value is invalid, it saves nothing, re-renders the typed values, and shows per-row errors.
- **Calculated values:** total, grade and grade_points are stored on `Mark` and recalculated by `apply_marks()` on every save. GPA, CGPA and status are calculated on request in `student_record()`, using **published offerings only**.
- **Semester format:** semesters are strings in the form `"Spring|Summer|Fall YYYY"`, validated by `SEMESTER_RE` and ordered by `grading.semester_key`.
- **Demo mode:** `app.config["DEMO_MODE"]` is False by default (tests run with it off); only `python app.py` turns it on. When off, `/demo/*` returns 404 and no demo UI renders. `demo_switch` logs in as a `DEMO_ACCOUNTS` user without a password; `demo_reset` calls `seed.load_demo_data()` (imported inside the view to avoid a circular import) and logs the same email back in.
- **UI:** Bootstrap 5.3 + Bootstrap Icons + Inter from jsDelivr; theme in `data-bs-theme` on `<html>`, saved in localStorage `srms-theme`. Child templates set `{% set bare_layout = true %}` to skip the shell (login does).

## Data model

| Table | Fields | Constraints |
|---|---|---|
| users | id, name, email, password_hash, role | email unique; role is admin / teacher / student |
| students | id, user_id, roll_no, current_semester | roll_no unique; current_semester 1–8 |
| courses | id, code, title, credit_hours | code unique; credit_hours 1–4 |
| offerings | id, course_id, teacher_id, semester, result_status | (course_id, semester) unique; result_status is draft / submitted / published |
| enrollments | id, student_id, offering_id | (student_id, offering_id) unique |
| marks | id, enrollment_id, quiz, assignment, midterm, final, total, grade, grade_points | one row per enrollment; components nullable |

Delete cascades:
- Deleting a student's user removes the student, their enrollments and marks.
- Deleting an offering removes its enrollments.

## Business rules (implemented in grading.py; SRS section 3.6)

- **BR-01 Components:** quiz 0–10, assignment 0–10, midterm 0–30, final 0–50. Decimals are allowed. Empty, non-numeric, NaN and Infinity values are rejected.
  - Error message format: `"<Component> marks must be between 0 and <max>"`. Non-numbers get `"Enter a number"`.
- **BR-02 Total:** the sum of the four components, rounded with **half up**, using Decimal (not Python's `round`). So 84.5 becomes 85 and 49.5 becomes 50.
- **BR-03 Grading scale:**

  | Total | Grade | Points |
  |---|---|---|
  | 85–100 | A | 4.00 |
  | 80–84 | A- | 3.67 |
  | 75–79 | B+ | 3.33 |
  | 71–74 | B | 3.00 |
  | 68–70 | B- | 2.67 |
  | 64–67 | C+ | 2.33 |
  | 61–63 | C | 2.00 |
  | 58–60 | C- | 1.67 |
  | 55–57 | D+ | 1.33 |
  | 50–54 | D | 1.00 |
  | 0–49 | F | 0.00 |

- **BR-04 GPA:** Σ(points × credit hours) / Σ credit hours, rounded half up to 2 decimals. An empty list gives 0.00.
- **BR-05 CGPA:** the same formula over all published courses of all semesters up to and including the current one.
- **BR-06 Status:**
  - CGPA < 2.00 → Probation.
  - Otherwise, any F this semester → Warning.
  - Otherwise → Good Standing.
- **BR-07 Lifecycle:** each offering's results follow Draft → Submitted → Published.

  | Who | Action | Result |
  |---|---|---|
  | Teacher | Save draft | Stays Draft |
  | Teacher | Submit | Only when every enrolled student has all 4 marks → Submitted |
  | Admin | Send back | Submitted → Draft |
  | Admin | Publish | Only Submitted can be published → Published |

  - Teachers cannot edit Submitted or Published results.
  - Enrollments cannot change after publishing.
  - Students see only Published results.

## Requirements (SRS section 3)

| ID | Requirement |
|---|---|
| REQ-01 | Login; wrong credentials show "Invalid email or password" |
| REQ-02 | Redirect to the role's dashboard |
| REQ-03 | Admin student CRUD: unique email and roll no; semester 1–8; can't delete a student with published results |
| REQ-04 | Course CRUD: unique code; credit hours 1–4; can't delete a course with enrollments |
| REQ-05 | Teacher CRUD and offerings: one offering per course per semester; can't delete an assigned teacher |
| REQ-06 | Enroll and remove students; locked after publish |
| REQ-07 | Teacher sees only their own offerings (otherwise 403) |
| REQ-08 | Enter the 4 components; save draft |
| REQ-09 | Validate components; nothing saved on error; typed input kept |
| REQ-10 | Auto total, grade and points; live preview |
| REQ-11 | GPA and CGPA from published results |
| REQ-12 | Academic status |
| REQ-13 | Result lifecycle and locking |
| REQ-14 | Student sees only their own published results |
| REQ-15 | Printable transcript (admin can view any student's) |
| REQ-16 | Server-side role checks: 403 for a wrong role, redirect to login when not logged in |
| REQ-17 | Change password (at least 8 characters) |
| REQ-18 | Demo mode: one-click switch between demo accounts (login page and sidebar) |
| REQ-19 | Demo mode: reset all data to the demo data |

Non-functional requirements (SRS section 6):
- NFR-01 Security
- NFR-02 Data integrity
- NFR-03 Reliability
- NFR-04 Usability (within 3 clicks)
- NFR-05 Performance (page loads under 2 seconds)
- NFR-06 Maintainability
- NFR-07 Portability
- NFR-08 Testability

## Tests and traceability

There are **167 automated tests, all passing**:
- `test_grading.py`: every grade cut-off (22 values), invalid totals, component limits, rounding, GPA/CGPA, status decision table rules R1–R4, semester ordering.
- `test_app.py`:
  - login (valid, wrong password, unknown email) and redirects
  - 403 per role, and a teacher opening another teacher's course
  - course credit hours BVA (0, 1, 4, 5, x), duplicate code and roll number, invalid email
  - student semester BVA (0, 1, 8, 9, x, empty), edit keeps password, delete blocked with published results, delete removes user and enrollments
  - offering create, duplicate offering, semester format (5 values), course/teacher required
  - offering delete (allowed when empty, blocked with enrollments), course delete removes its empty offerings
  - teacher add (can log in; name, email, duplicate email, password length checks), edit (blank password kept, password change, duplicate email, 404 for non-teacher), delete (blocked while assigned, allowed once free)
  - enrollment: enroll, none selected, no duplicates, remove, enroll and remove locked after publishing
  - transcript: student view, hidden before publishing, semester order and CGPA, admin view, 404, 403 for students
  - valid and invalid marks (nothing saved on error), submit with missing marks
  - full lifecycle, editing locked after submit, can't publish a draft, send back
  - students isolated from each other, change password (too short, wrong current password)
  - `test_demo.py`: demo mode off by default and unreachable when off, switching, unknown/deleted accounts, reset restores data and keeps the user logged in
  - every SRS section 7 message is asserted; `test_srs_section7_messages_exist_in_code` fails if section 7 lists a message the code no longer produces

Requirements **not yet covered by automated tests** (manual tests listed in the SRS):
- REQ-15: printing from the browser (the page content is automated)

Adding automated tests for these is a good next task.

## Demo data (seed.py)

**Accounts:**

| Role | Email | Password | Courses |
|---|---|---|---|
| Admin | admin@test.com | admin123 | |
| Teacher | ayesha@test.com (Dr. Ayesha Khan) | teacher123 | CS101, SE301 |
| Teacher | bilal@test.com (Mr. Bilal Ahmed) | teacher123 | CS201, CS301, CS302L |
| Students | student1@test.com … student10@test.com | student123 | roll numbers SE-001 … SE-010 |

**Courses:** CS101 (4 credit hours), CS201 (3), SE301 SVV (3), CS301 (3), CS302L lab (1).

**Offerings:**

| Semester | Offering | Status | Why |
|---|---|---|---|
| Spring 2026 | CS101, CS201 | Published | |
| Fall 2026 | CS301 | Published | |
| Fall 2026 | SE301 | **Submitted** | For the admin to publish live in the demo |
| Fall 2026 | CS302L | **Draft** | Some rows blank, for the teacher to complete in the demo |

**Boundary totals included on purpose:** 49, 50, 84, 85, 100.
- **student3 (Hamza):** gets 49 = F in SE301 with a good CGPA, so he shows **Warning** once SE301 is published.
- **student10 (Areeba):** CGPA below 2.00, so she shows **Probation**.

## Rules for changes

1. **Keep the IDs stable.** If you change a business rule, update grading.py, the related tests and the SRS (sections 3.6 and 7) together. Never renumber REQ, BR or NFR IDs, because the testing profile references them.
2. **Business rules belong in grading.py** as pure, unit-testable functions. Routes call them; templates never calculate grades.
3. **Every new feature gets a REQ ID and at least one test** in `tests/`. Run `pytest` before finishing. All tests must pass.
4. **Validate on the server** and keep exact error message texts. The tests assert on them, and the SRS section 7 table lists them.
5. **Stay in scope.** Out of scope: email notifications, password reset by email, attendance, course repeats/grade improvement, file uploads, mobile app. If added, they need SRS updates first.
6. **Match the existing UI style:** the sidebar shell in `base.html`, `page-header` / `card` / `card-header-x` layout, macros from `macros.html` (pills, stat tiles, empty states, search), Bootstrap Icons, CSS tokens in `style.css` (never hard-code colours that break dark mode), flash categories success / danger / info / warning.
7. **After changing models,** delete `app.db` and re-run `python seed.py`. There are no migrations.
8. **Write commit messages in plain English.** The GitHub user is ZR792.

## Status and next steps

- Done:
  - working system
  - SRS v1.0
  - 167 passing tests
  - README with run steps and a demo script
- Before submission:
  - fill in the SRS title page (university logo, instructor name, group member names)
  - if the Word SRS is brought up to date, recheck the static page numbers in its table of contents
- To do: **testing profile document**. Suggested contents:
  - test plan
  - test design: EP, BVA, decision table, state transition diagram, and a control flow graph with cyclomatic complexity for `get_grade` / `calculate_gpa`
  - test cases with expected / actual / status
  - bug log
  - RTM (start from SRS section 9)
  - pytest results screenshot
  - test summary report
