"""Integration / system tests through the web layer (Flask test client)."""
import os
import sys

import pytest
from werkzeug.security import generate_password_hash

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app  # noqa: E402
from models import Course, Enrollment, Mark, Offering, Student, User, db  # noqa: E402


@pytest.fixture()
def app(tmp_path):
    app = create_app({"TESTING": True,
                      "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'test.db'}"})
    with app.app_context():
        t1 = User(name="Teacher One", email="t1@test.com", role="teacher",
                  password_hash=generate_password_hash("teacher123"))
        t2 = User(name="Teacher Two", email="t2@test.com", role="teacher",
                  password_hash=generate_password_hash("teacher123"))
        s_user = User(name="Student One", email="s1@test.com", role="student",
                      password_hash=generate_password_hash("student123"))
        s2_user = User(name="Student Two", email="s2@test.com", role="student",
                       password_hash=generate_password_hash("student123"))
        s1 = Student(user=s_user, roll_no="SE-001", current_semester=5)
        s2 = Student(user=s2_user, roll_no="SE-002", current_semester=5)
        course = Course(code="SE301", title="SVV", credit_hours=3)
        other = Course(code="CS201", title="DS", credit_hours=4)
        o1 = Offering(course=course, teacher=t1, semester="Fall 2026")
        o2 = Offering(course=other, teacher=t2, semester="Fall 2026")
        db.session.add_all([t1, t2, s1, s2, course, other, o1, o2,
                            Enrollment(student=s1, offering=o1),
                            Enrollment(student=s2, offering=o1)])
        db.session.commit()
    yield app


@pytest.fixture()
def client(app):
    return app.test_client()


def login(client, email, password):
    return client.post("/login", data={"email": email, "password": password},
                       follow_redirects=True)


def marks_form(app, rows, action="save"):
    """rows: {roll_no: (quiz, assignment, midterm, final)}"""
    data = {"action": action}
    with app.app_context():
        for enr in Enrollment.query.all():
            vals = rows.get(enr.student.roll_no)
            if enr.offering.course.code != "SE301":
                continue
            for comp, v in zip(["quiz", "assignment", "midterm", "final"], vals or ("", "", "", "")):
                data[f"{comp}_{enr.id}"] = str(v)
    return data


# ---- REQ-01 / REQ-02 login ----------------------------------------------------
def test_login_success_redirects_to_role_dashboard(client):
    r = login(client, "t1@test.com", "teacher123")
    assert b"My courses" in r.data


def test_login_wrong_password(client):
    r = login(client, "t1@test.com", "wrong-pass")
    assert b"Invalid email or password" in r.data


def test_login_unknown_email(client):
    r = login(client, "nobody@test.com", "teacher123")
    assert b"Invalid email or password" in r.data


def test_pages_require_login(client):
    r = client.get("/admin")
    assert r.status_code == 302 and "/login" in r.location


# ---- REQ-16 role-based access -------------------------------------------------
@pytest.mark.parametrize("email, password, url", [
    ("s1@test.com", "student123", "/admin"),
    ("s1@test.com", "student123", "/teacher"),
    ("t1@test.com", "teacher123", "/admin/students"),
    ("t1@test.com", "teacher123", "/student"),
    ("admin@test.com", "admin123", "/teacher"),
])
def test_wrong_role_gets_403(client, email, password, url):
    login(client, email, password)
    r = client.get(url)
    assert r.status_code == 403 and b"Access denied" in r.data


def test_teacher_cannot_open_other_teachers_course(client):
    login(client, "t1@test.com", "teacher123")
    assert client.get("/teacher/offerings/2/marks").status_code == 403


# ---- REQ-04 course validation -------------------------------------------------
@pytest.mark.parametrize("ch, ok", [("0", False), ("1", True), ("4", True), ("5", False), ("x", False)])
def test_course_credit_hours_boundaries(client, app, ch, ok):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/courses/new", data={"code": "NEW1", "title": "New", "credit_hours": ch},
                    follow_redirects=True)
    with app.app_context():
        assert (Course.query.filter_by(code="NEW1").first() is not None) == ok
    if not ok:
        assert b"Credit hours must be between 1 and 4" in r.data


def test_duplicate_course_code_rejected(client):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/courses/new", data={"code": "se301", "title": "Dup", "credit_hours": "3"},
                    follow_redirects=True)
    assert b"Course code already exists" in r.data


def test_cannot_delete_course_with_enrollments(client):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/courses/1/delete", follow_redirects=True)
    assert b"Cannot delete a course with enrolled students" in r.data


def test_delete_course_also_deletes_its_empty_offerings(client, app):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/courses/2/delete", follow_redirects=True)
    assert b"Course deleted" in r.data
    with app.app_context():
        assert db.session.get(Course, 2) is None
        assert db.session.get(Offering, 2) is None


# ---- REQ-05 offering delete ---------------------------------------------------
def test_delete_offering_without_enrollments(client, app):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/offerings/2/delete", follow_redirects=True)
    assert b"Course offering deleted" in r.data
    with app.app_context():
        assert db.session.get(Offering, 2) is None
        assert db.session.get(Course, 2) is not None   # the course itself stays


def test_cannot_delete_offering_with_enrollments(client, app):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/offerings/1/delete", follow_redirects=True)
    assert b"Cannot delete an offering with enrolled students" in r.data
    with app.app_context():
        assert db.session.get(Offering, 1) is not None
        assert Enrollment.query.filter_by(offering_id=1).count() == 2


# ---- REQ-05 offering create and teacher delete --------------------------------
def ids(app):
    """Database ids of the fixture's courses and users, looked up by key."""
    with app.app_context():
        return {
            "SE301": Course.query.filter_by(code="SE301").first().id,
            "t1": User.query.filter_by(email="t1@test.com").first().id,
            "t2": User.query.filter_by(email="t2@test.com").first().id,
            "s1": User.query.filter_by(email="s1@test.com").first().id,
        }


def test_admin_creates_offering(client, app):
    i = ids(app)
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/offerings", data={"course_id": i["SE301"], "teacher_id": i["t2"],
                                              "semester": "spring 2027"}, follow_redirects=True)
    assert b"Course offering created" in r.data
    with app.app_context():
        o = Offering.query.filter_by(course_id=i["SE301"], semester="Spring 2027").first()
        assert o is not None and o.teacher_id == i["t2"] and o.result_status == "draft"


def test_duplicate_offering_rejected(client, app):
    i = ids(app)
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/offerings", data={"course_id": i["SE301"], "teacher_id": i["t2"],
                                              "semester": "Fall 2026"}, follow_redirects=True)
    assert b"This course is already offered in that semester" in r.data
    with app.app_context():
        assert Offering.query.filter_by(course_id=i["SE301"], semester="Fall 2026").count() == 1


@pytest.mark.parametrize("semester", ["Autumn 2026", "Fall 26", "2026", "Fall2026", ""])
def test_offering_semester_format_rejected(client, app, semester):
    i = ids(app)
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/offerings", data={"course_id": i["SE301"], "teacher_id": i["t2"],
                                              "semester": semester}, follow_redirects=True)
    assert b"Semester must look like &#39;Fall 2026&#39;" in r.data   # quotes are HTML-escaped
    with app.app_context():
        assert Offering.query.count() == 2


def test_offering_requires_course_and_teacher(client, app):
    i = ids(app)
    login(client, "admin@test.com", "admin123")
    # no course chosen, and a student's id given as the teacher
    r = client.post("/admin/offerings", data={"course_id": "", "teacher_id": i["s1"],
                                              "semester": "Spring 2027"}, follow_redirects=True)
    assert b"Select a course" in r.data and b"Select a teacher" in r.data
    with app.app_context():
        assert Offering.query.count() == 2


def test_cannot_delete_assigned_teacher(client, app):
    i = ids(app)
    login(client, "admin@test.com", "admin123")
    r = client.post(f"/admin/teachers/{i['t1']}/delete", follow_redirects=True)
    assert b"Cannot delete a teacher assigned to a course offering" in r.data
    with app.app_context():
        assert db.session.get(User, i["t1"]) is not None


def test_delete_unassigned_teacher(client, app):
    i = ids(app)
    login(client, "admin@test.com", "admin123")
    client.post("/admin/offerings/2/delete")          # frees t2 (offering 2 has no students)
    r = client.post(f"/admin/teachers/{i['t2']}/delete", follow_redirects=True)
    assert b"Teacher deleted" in r.data
    with app.app_context():
        assert db.session.get(User, i["t2"]) is None


def test_admin_adds_teacher_who_can_log_in(client, app):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/teachers/new", data={
        "name": "Teacher Three", "email": "T3@Test.com", "password": "teacher123"},
        follow_redirects=True)
    assert b"Teacher saved" in r.data
    with app.app_context():
        t = User.query.filter_by(email="t3@test.com").first()      # email stored lower-case
        assert t is not None and t.role == "teacher" and t.name == "Teacher Three"
    client.get("/logout")
    assert b"My courses" in login(client, "t3@test.com", "teacher123").data


@pytest.mark.parametrize("form, message", [
    ({"name": "", "email": "t3@test.com", "password": "teacher123"}, b"Name is required"),
    ({"name": "T3", "email": "not-an-email", "password": "teacher123"}, b"Enter a valid email"),
    ({"name": "T3", "email": "t1@test.com", "password": "teacher123"}, b"Email already exists"),
    ({"name": "T3", "email": "t3@test.com", "password": ""}, b"Password must be at least 8 characters"),
    ({"name": "T3", "email": "t3@test.com", "password": "1234567"}, b"Password must be at least 8 characters"),
])
def test_add_teacher_validation(client, app, form, message):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/teachers/new", data=form, follow_redirects=True)
    assert message in r.data
    with app.app_context():
        assert User.query.filter_by(role="teacher").count() == 2


def test_admin_edits_teacher_keeps_password(client, app):
    i = ids(app)
    login(client, "admin@test.com", "admin123")
    r = client.post(f"/admin/teachers/{i['t1']}/edit", data={
        "name": "Teacher One Renamed", "email": "t1@test.com", "password": ""},
        follow_redirects=True)
    assert b"Teacher saved" in r.data
    with app.app_context():
        assert db.session.get(User, i["t1"]).name == "Teacher One Renamed"
    client.get("/logout")
    assert b"My courses" in login(client, "t1@test.com", "teacher123").data


def test_admin_changes_teacher_password(client, app):
    i = ids(app)
    login(client, "admin@test.com", "admin123")
    client.post(f"/admin/teachers/{i['t1']}/edit", data={
        "name": "Teacher One", "email": "t1@test.com", "password": "newpass123"})
    client.get("/logout")
    assert b"Invalid email or password" in login(client, "t1@test.com", "teacher123").data
    assert b"My courses" in login(client, "t1@test.com", "newpass123").data


def test_edit_teacher_to_existing_email_rejected(client, app):
    i = ids(app)
    login(client, "admin@test.com", "admin123")
    r = client.post(f"/admin/teachers/{i['t1']}/edit", data={
        "name": "Teacher One", "email": "t2@test.com", "password": ""}, follow_redirects=True)
    assert b"Email already exists" in r.data
    with app.app_context():
        assert db.session.get(User, i["t1"]).email == "t1@test.com"


def test_edit_teacher_url_rejects_non_teacher(client, app):
    i = ids(app)
    login(client, "admin@test.com", "admin123")
    assert client.get(f"/admin/teachers/{i['s1']}/edit").status_code == 404


# ---- REQ-06 enrollment --------------------------------------------------------
def publish_offering_1(client, app):
    submit_all(client, app)
    login(client, "admin@test.com", "admin123")
    client.post("/admin/offerings/1/publish")
    with app.app_context():
        assert db.session.get(Offering, 1).result_status == "published"


def test_admin_enrolls_students(client, app):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/offerings/2", data={"student_ids": ["1", "2"]}, follow_redirects=True)
    assert b"2 student(s) enrolled" in r.data
    with app.app_context():
        assert Enrollment.query.filter_by(offering_id=2).count() == 2


def test_enroll_with_no_students_selected(client, app):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/offerings/2", data={}, follow_redirects=True)
    assert b"No students selected" in r.data
    with app.app_context():
        assert Enrollment.query.filter_by(offering_id=2).count() == 0


def test_enrolling_twice_creates_no_duplicate(client, app):
    login(client, "admin@test.com", "admin123")
    client.post("/admin/offerings/1", data={"student_ids": ["1"]})
    with app.app_context():
        assert Enrollment.query.filter_by(offering_id=1, student_id=1).count() == 1


def test_admin_removes_student(client, app):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/enrollments/1/delete", follow_redirects=True)
    assert b"Student removed from the course" in r.data
    with app.app_context():
        assert db.session.get(Enrollment, 1) is None
        assert Enrollment.query.filter_by(offering_id=1).count() == 1


def test_cannot_enroll_after_publish(client, app):
    publish_offering_1(client, app)
    with app.app_context():
        u = User(name="Student Three", email="s3@test.com", role="student",
                 password_hash=generate_password_hash("student123"))
        db.session.add(Student(user=u, roll_no="SE-003", current_semester=5))
        db.session.commit()
        sid = Student.query.filter_by(roll_no="SE-003").first().id
    r = client.post("/admin/offerings/1", data={"student_ids": [str(sid)]}, follow_redirects=True)
    assert b"Cannot change enrollments after results are published" in r.data
    with app.app_context():
        assert Enrollment.query.filter_by(offering_id=1).count() == 2


def test_cannot_remove_student_after_publish(client, app):
    publish_offering_1(client, app)
    r = client.post("/admin/enrollments/1/delete", follow_redirects=True)
    assert b"Cannot change enrollments after results are published" in r.data
    with app.app_context():
        assert db.session.get(Enrollment, 1) is not None


# ---- REQ-03 student validation ------------------------------------------------
def test_duplicate_roll_number_rejected(client):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/students/new", data={
        "name": "X", "email": "x@test.com", "roll_no": "SE-001",
        "current_semester": "3", "password": "password1"}, follow_redirects=True)
    assert b"Roll number already exists" in r.data


def test_invalid_email_rejected(client):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/students/new", data={
        "name": "X", "email": "not-an-email", "roll_no": "SE-099",
        "current_semester": "3", "password": "password1"}, follow_redirects=True)
    assert b"Enter a valid email" in r.data


@pytest.mark.parametrize("sem, ok", [("0", False), ("1", True), ("8", True), ("9", False),
                                     ("x", False), ("", False)])
def test_student_semester_boundaries(client, app, sem, ok):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/students/new", data={
        "name": "New Student", "email": "new@test.com", "roll_no": "SE-050",
        "current_semester": sem, "password": "password1"}, follow_redirects=True)
    with app.app_context():
        assert (Student.query.filter_by(roll_no="SE-050").first() is not None) == ok
    if not ok:
        assert b"Semester must be between 1 and 8" in r.data


def test_admin_edits_student_keeps_password(client, app):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/students/1/edit", data={
        "name": "Student One Renamed", "email": "s1@test.com", "roll_no": "SE-001",
        "current_semester": "6", "password": ""}, follow_redirects=True)
    assert b"Student saved" in r.data
    with app.app_context():
        s = db.session.get(Student, 1)
        assert (s.user.name, s.current_semester) == ("Student One Renamed", 6)
    client.get("/logout")
    assert b"Invalid email or password" not in login(client, "s1@test.com", "student123").data


def test_cannot_delete_student_with_published_results(client, app):
    publish_offering_1(client, app)
    r = client.post("/admin/students/1/delete", follow_redirects=True)
    assert b"Cannot delete a student with published results" in r.data
    with app.app_context():
        assert db.session.get(Student, 1) is not None
        assert User.query.filter_by(email="s1@test.com").first() is not None


def test_delete_student_without_published_results(client, app):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/students/1/delete", follow_redirects=True)
    assert b"Student deleted" in r.data
    with app.app_context():
        assert db.session.get(Student, 1) is None
        assert User.query.filter_by(email="s1@test.com").first() is None
        assert Enrollment.query.filter_by(student_id=1).count() == 0   # enrollments removed too


# ---- REQ-08 / REQ-09 / REQ-10 marks entry -------------------------------------
def test_valid_marks_saved_and_graded(client, app):
    login(client, "t1@test.com", "teacher123")
    client.post("/teacher/offerings/1/marks",
                data=marks_form(app, {"SE-001": (8.5, 8, 28, 40), "SE-002": (5, 5, 15, 24)}))
    with app.app_context():
        m1 = Student.query.filter_by(roll_no="SE-001").first().enrollments[0].mark
        m2 = Student.query.filter_by(roll_no="SE-002").first().enrollments[0].mark
        assert (m1.total, m1.grade, m1.grade_points) == (85, "A", 4.0)
        assert (m2.total, m2.grade) == (49, "F")


@pytest.mark.parametrize("row, message", [
    ((10, 10, 31, 50), b"Midterm marks must be between 0 and 30"),
    ((11, 10, 30, 50), b"Quiz marks must be between 0 and 10"),
    ((-1, 10, 30, 50), b"Quiz marks must be between 0 and 10"),
    ((10, 10, 30, "abc"), b"Enter a number"),
    ((10, "", 30, 50), b"Assignment: Enter a number"),
    (("", 10, 30, 50), b"Quiz: Enter a number"),
])
def test_invalid_marks_rejected_nothing_saved(client, app, row, message):
    login(client, "t1@test.com", "teacher123")
    r = client.post("/teacher/offerings/1/marks",
                    data=marks_form(app, {"SE-001": row, "SE-002": (5, 5, 15, 24)}))
    assert message in r.data
    assert b"Some marks are invalid. Fix the highlighted rows; nothing was saved." in r.data
    with app.app_context():
        assert all(e.mark is None for e in Enrollment.query.all())


def test_submit_requires_all_students(client):
    login(client, "t1@test.com", "teacher123")
    r = client.post("/teacher/offerings/1/marks",
                    data={"action": "submit", "quiz_1": "10", "assignment_1": "10",
                          "midterm_1": "30", "final_1": "50"})
    assert b"Enter marks for all students before submitting" in r.data


# ---- REQ-13 / REQ-14 result lifecycle -----------------------------------------
def submit_all(client, app):
    login(client, "t1@test.com", "teacher123")
    client.post("/teacher/offerings/1/marks",
                data=marks_form(app, {"SE-001": (10, 10, 30, 50), "SE-002": (5, 5, 15, 24)}, "submit"))
    client.get("/logout")


def test_lifecycle_draft_submitted_published(client, app):
    submit_all(client, app)
    with app.app_context():
        assert db.session.get(Offering, 1).result_status == "submitted"
    # student cannot see it yet
    login(client, "s1@test.com", "student123")
    assert b"No published results yet" in client.get("/student").data
    client.get("/logout")
    # admin publishes
    login(client, "admin@test.com", "admin123")
    client.post("/admin/offerings/1/publish")
    client.get("/logout")
    with app.app_context():
        assert db.session.get(Offering, 1).result_status == "published"
    login(client, "s1@test.com", "student123")
    page = client.get("/student").data
    assert b"4.00" in page and b"Good Standing" in page


def test_teacher_cannot_edit_after_submit(client, app):
    submit_all(client, app)
    login(client, "t1@test.com", "teacher123")
    r = client.post("/teacher/offerings/1/marks",
                    data=marks_form(app, {"SE-001": (0, 0, 0, 0), "SE-002": (0, 0, 0, 0)}),
                    follow_redirects=True)
    assert b"Results are locked and cannot be edited" in r.data
    with app.app_context():
        assert Student.query.filter_by(roll_no="SE-001").first().enrollments[0].mark.total == 100


def test_cannot_publish_a_draft(client):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/offerings/1/publish", follow_redirects=True)
    assert b"Only submitted results can be published" in r.data


def test_send_back_returns_to_draft(client, app):
    submit_all(client, app)
    login(client, "admin@test.com", "admin123")
    client.post("/admin/offerings/1/send-back")
    with app.app_context():
        assert db.session.get(Offering, 1).result_status == "draft"


def test_student_sees_only_own_results_and_status(client, app):
    submit_all(client, app)
    login(client, "admin@test.com", "admin123")
    client.post("/admin/offerings/1/publish")
    client.get("/logout")
    login(client, "s2@test.com", "student123")
    page = client.get("/student/results").data
    assert b"Probation" in page          # 49 -> F, GPA 0.00 -> CGPA < 2.00
    assert b"Student One" not in page


# ---- REQ-15 transcript --------------------------------------------------------
def test_student_transcript_shows_published_semester(client, app):
    publish_offering_1(client, app)
    client.get("/logout")
    login(client, "s1@test.com", "student123")
    r = client.get("/student/transcript")
    assert r.status_code == 200
    page = r.data
    assert b"Student One" in page and b"SE-001" in page
    assert b"Fall 2026" in page and b"SE301" in page
    assert b"GPA 4.00" in page and b"CGPA 4.00" in page and b"Good Standing" in page
    assert b"window.print()" in page


def test_transcript_hides_unpublished_results(client, app):
    submit_all(client, app)          # submitted, not published
    login(client, "s1@test.com", "student123")
    page = client.get("/student/transcript").data
    assert b"No published results yet" in page
    assert b"SE301" not in page


def test_transcript_orders_semesters_and_calculates_cgpa(client, app):
    with app.app_context():
        from app import apply_marks
        s1 = Student.query.filter_by(roll_no="SE-001").first()
        spring = Offering(course=Course.query.filter_by(code="CS201").first(),
                          teacher=User.query.filter_by(email="t2@test.com").first(),
                          semester="Spring 2026", result_status="published")
        enr = Enrollment(student=s1, offering=spring)
        mark = Mark(enrollment=enr)
        db.session.add_all([spring, enr, mark])
        apply_marks(mark, {"quiz": 7, "assignment": 7, "midterm": 21, "final": 35})  # 70 -> B-
        db.session.commit()
    publish_offering_1(client, app)  # Fall 2026: SE301 = 100 -> A
    client.get("/logout")
    login(client, "s1@test.com", "student123")
    page = client.get("/student/transcript").data
    assert page.index(b"Spring 2026") < page.index(b"Fall 2026")
    assert b"GPA 2.67" in page and b"CGPA 2.67" in page     # Spring: CS201, 4 cr
    assert b"CGPA 3.24" in page                             # (2.67*4 + 4.00*3) / 7


def test_admin_views_any_student_transcript(client, app):
    publish_offering_1(client, app)
    r = client.get("/admin/students/2/transcript")
    assert r.status_code == 200
    assert b"SE-002" in r.data and b"SE301" in r.data and b"Probation" in r.data
    assert b"SE-001" not in r.data


def test_admin_transcript_unknown_student_is_404(client):
    login(client, "admin@test.com", "admin123")
    assert client.get("/admin/students/999/transcript").status_code == 404


def test_student_cannot_open_admin_transcript(client):
    login(client, "s1@test.com", "student123")
    assert client.get("/admin/students/2/transcript").status_code == 403


# ---- change password ----------------------------------------------------------
def test_change_password_min_length(client):
    login(client, "s1@test.com", "student123")
    r = client.post("/change-password", data={"old_password": "student123", "new_password": "short"})
    assert b"Password must be at least 8 characters" in r.data


# ---- section 7 error messages not covered above -------------------------------
def test_change_password_wrong_current_password(client):
    login(client, "s1@test.com", "student123")
    r = client.post("/change-password", data={"old_password": "wrong-pass",
                                               "new_password": "newpass123"})
    assert b"Current password is incorrect" in r.data
    client.get("/logout")
    assert b"Invalid email or password" not in login(client, "s1@test.com", "student123").data


def test_cannot_send_back_a_draft(client, app):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/offerings/1/send-back", follow_redirects=True)
    assert b"Only submitted results can be sent back" in r.data
    with app.app_context():
        assert db.session.get(Offering, 1).result_status == "draft"


def test_course_code_and_title_required(client, app):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/courses/new", data={"code": " ", "title": "", "credit_hours": "3"},
                    follow_redirects=True)
    assert b"Course code is required" in r.data and b"Course title is required" in r.data
    with app.app_context():
        assert Course.query.count() == 2


def test_roll_number_required(client, app):
    login(client, "admin@test.com", "admin123")
    r = client.post("/admin/students/new", data={
        "name": "X", "email": "x@test.com", "roll_no": "", "current_semester": "3",
        "password": "password1"}, follow_redirects=True)
    assert b"Roll number is required" in r.data
    with app.app_context():
        assert Student.query.count() == 2


def test_srs_section7_messages_exist_in_code():
    """Every message listed in SRS section 7 must be produced by the code (SRS is the contract)."""
    import html
    import re

    import grading
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    srs = open(os.path.join(root, "docs", "SRS.md"), encoding="utf-8").read()
    section = srs.split("## 7.0", 1)[1].split("\n## ", 1)[0]
    code = "".join(open(os.path.join(root, f), encoding="utf-8").read()
                   for f in ("app.py", "grading.py"))
    # messages the code builds from a template rather than writing out in full
    code += "".join(f"{grading.COMPONENT_LABEL[c]} marks must be between 0 and {m}\n"
                    f"{grading.COMPONENT_LABEL[c]}: Enter a number\n"
                    for c, m in grading.COMPONENT_MAX.items())
    rows = [line for line in section.splitlines()
            if line.startswith("| ") and not line.startswith("| Field / action")]
    assert len(rows) >= 30
    missing = []
    for row in rows:
        shown = html.unescape(row.strip("| ").split(" | ")[2])
        shown = re.sub(r"^<Component>: (.*?) \(e\.g\. \"(.*)\"\)$", r"\2", shown)
        for message in shown.split(" / "):
            if message.strip() not in code:
                missing.append(message.strip())
    assert not missing, f"SRS section 7 messages not found in the code: {missing}"
