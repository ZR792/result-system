# Student Result Management System (SRMS)

Web system for the Software Verification and Validation project. Admins manage students, teachers, courses and course offerings; teachers enter marks; students view grades, GPA, CGPA, academic status and a printable transcript.

**Stack:** Python 3.10+, Flask, Flask-SQLAlchemy (SQLite), Flask-Login, Bootstrap 5, PyTest.

## Run it (3 commands)

```bash
pip install -r requirements.txt
python seed.py        # creates app.db with demo data (re-run any time to reset)
python app.py         # open http://127.0.0.1:5000
```

`python app.py` starts in **demo mode**: the login page and the sidebar list the demo accounts, so you can switch between admin, teacher and student with one click, and a **Reset demo data** button restores the original data. `python seed.py` does the same reset from the command line and works while the app is running. Turn demo mode off with `SRMS_DEMO_MODE=0` (PowerShell: `$env:SRMS_DEMO_MODE="0"`).

Bootstrap loads from a CDN, so the pages look plain without internet; everything still works.

## Put it online (Render, free)

The repository is ready to deploy: `render.yaml` describes the service and `wsgi.py` starts the app with debug mode off, demo mode on, and the demo data loaded automatically the first time.

1. Sign up at https://render.com with your GitHub account and allow it to see this repository.
2. In Render choose **New + > Blueprint**, pick this repository, and click **Apply**.
3. Wait for the build (a few minutes). The site appears at an address like `https://srms-xxxx.onrender.com`.

Notes:
- On the free plan the site sleeps after 15 minutes without visitors; the first visit after that takes about a minute. Open it a few minutes before presenting.
- The free plan does not keep files when the service restarts or redeploys, so the data goes back to the demo data. **Reset demo data** in the sidebar does the same at any time.
- Anyone with the link can use the demo accounts, including the admin. Share the link only with the people who need it, and turn demo mode off (`SRMS_DEMO_MODE=0`) if the site will stay online.

## Demo accounts

| Role | Email | Password |
|---|---|---|
| Admin | admin@test.com | admin123 |
| Teacher | ayesha@test.com | teacher123 (CS101, SE301) |
| Teacher | bilal@test.com | teacher123 (CS201, CS301, CS302L) |
| Student | student1@test.com … student10@test.com | student123 |

## Demo script for the instructor (about 5 minutes)

Use the demo panel in the sidebar to switch users; no logging out is needed. Start with **Reset demo data** so everything is in its original state.

1. **Teacher (bilal@test.com):** open CS302L (Draft). Type `31` in a Midterm box and click Save, which is rejected. Fill the empty rows, then click **Submit results**.
2. **Admin:** the dashboard shows SE301 and CS302L waiting. Open one, check the marks, click **Publish**.
3. **Student (student3@test.com, Hamza):** SE301 total 49 is an F with CGPA above 2.00, so the status is **Warning**.
4. **Student (student10@test.com, Areeba):** CGPA below 2.00, so the status is **Probation**.
5. **Security:** while logged in as a student, open `/admin`, which returns **403 Access denied**.
6. **Tests:** run `pytest -v` (167 automated tests).

## Run the tests

```bash
pytest -v
```

- `tests/test_grading.py`: unit tests for every business rule (boundary values, equivalence classes, status decision table).
- `tests/test_app.py`: integration and system tests through the web layer (login, roles, validation, result lifecycle).

## Project structure

```
app.py          routes, access control, validation
models.py       database tables
grading.py      business rules: total, grade, GPA, CGPA, status (no Flask code)
seed.py         demo data with boundary marks
templates/      Jinja2 pages (admin/, teacher/, student/)
static/         CSS
tests/          PyTest suites
```
