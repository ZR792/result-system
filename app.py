"""Student Result Management System - Flask application.

Run:  python app.py   then open http://127.0.0.1:5000
"""
import os
import re
from functools import wraps

from flask import Flask, abort, flash, redirect, render_template, request, url_for
from flask_login import LoginManager, current_user, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

import grading
from models import Course, Enrollment, Mark, Offering, Student, User, db

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
SEMESTER_RE = re.compile(r"^(Spring|Summer|Fall) \d{4}$")
COMPONENTS = ["quiz", "assignment", "midterm", "final"]

# Demo mode (REQ-18, REQ-19): one-click accounts from seed.py, shown only when DEMO_MODE is on.
DEMO_ACCOUNTS = [
    {"key": "admin", "email": "admin@test.com", "name": "System Admin", "role": "admin",
     "note": "Manage data, publish results"},
    {"key": "ayesha", "email": "ayesha@test.com", "name": "Dr. Ayesha Khan", "role": "teacher",
     "note": "Teacher · CS101, SE301"},
    {"key": "bilal", "email": "bilal@test.com", "name": "Mr. Bilal Ahmed", "role": "teacher",
     "note": "Teacher · CS302L in draft"},
    {"key": "ali", "email": "student1@test.com", "name": "Ali Raza", "role": "student",
     "note": "Student · Good Standing"},
    {"key": "hamza", "email": "student3@test.com", "name": "Hamza Sheikh", "role": "student",
     "note": "Student · F in SE301"},
    {"key": "areeba", "email": "student10@test.com", "name": "Areeba Khan", "role": "student",
     "note": "Student · Probation"},
]
DEMO_BY_KEY = {a["key"]: a for a in DEMO_ACCOUNTS}

login_manager = LoginManager()
login_manager.login_view = "login"
login_manager.login_message = "Please log in to continue."


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def role_required(*roles):
    """Server-side role check (REQ-16). Wrong role -> 403."""
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                return login_manager.unauthorized()
            if current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapper
    return decorator


# ---------------------------------------------------------------- helpers
def validate_user_fields(form, user=None, password_required=True):
    errors = []
    name = form.get("name", "").strip()
    email = form.get("email", "").strip().lower()
    password = form.get("password", "")
    if not name:
        errors.append("Name is required")
    if not EMAIL_RE.match(email):
        errors.append("Enter a valid email")
    else:
        existing = User.query.filter_by(email=email).first()
        if existing and (user is None or existing.id != user.id):
            errors.append("Email already exists")
    if password_required or password:
        if len(password) < 8:
            errors.append("Password must be at least 8 characters")
    return errors


def student_record(student):
    """Published results grouped by semester with GPA, CGPA and status (REQ-11, REQ-12)."""
    rows = []
    for enr in student.enrollments:
        off = enr.offering
        if off.result_status != "published" or not enr.mark or enr.mark.total is None:
            continue
        rows.append({"semester": off.semester, "code": off.course.code,
                     "title": off.course.title, "ch": off.course.credit_hours,
                     "mark": enr.mark})
    semesters = sorted({r["semester"] for r in rows}, key=grading.semester_key)
    record, cumulative = [], []
    for sem in semesters:
        courses = sorted([r for r in rows if r["semester"] == sem], key=lambda r: r["code"])
        pairs = [(r["mark"].grade_points, r["ch"]) for r in courses]
        cumulative.extend(pairs)
        cgpa = grading.calculate_cgpa(cumulative)
        has_f = any(r["mark"].grade == "F" for r in courses)
        record.append({
            "semester": sem, "courses": courses,
            "credits": sum(r["ch"] for r in courses),
            "gpa": grading.calculate_gpa(pairs), "cgpa": cgpa,
            "status": grading.get_status(cgpa, has_f),
        })
    return record


def apply_marks(mark, values):
    """Store components and recalculate total, grade and grade points."""
    for comp in COMPONENTS:
        setattr(mark, comp, values[comp])
    if mark.complete:
        mark.total = grading.calculate_total(mark.quiz, mark.assignment, mark.midterm, mark.final)
        mark.grade, mark.grade_points = grading.get_grade(mark.total)
    else:
        mark.total = mark.grade = mark.grade_points = None


# ---------------------------------------------------------------- app factory
def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "svv-project-dev-key"),
        SQLALCHEMY_DATABASE_URI="sqlite:///" + os.path.join(BASE_DIR, "app.db"),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        DEMO_MODE=False,  # off unless asked for; `python app.py` turns it on (see __main__)
    )
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    login_manager.init_app(app)

    with app.app_context():
        db.create_all()
        if not User.query.filter_by(role="admin").first():
            db.session.add(User(name="System Admin", email="admin@test.com", role="admin",
                                password_hash=generate_password_hash("admin123")))
            db.session.commit()

    register_routes(app)
    return app


def register_routes(app):
    @app.context_processor
    def inject_globals():
        waiting = 0
        if current_user.is_authenticated and current_user.role == "admin":
            waiting = Offering.query.filter_by(result_status="submitted").count()
        return {"COMPONENTS": COMPONENTS, "COMPONENT_MAX": grading.COMPONENT_MAX,
                "COMPONENT_LABEL": grading.COMPONENT_LABEL, "waiting_count": waiting,
                "DEMO_MODE": app.config["DEMO_MODE"], "DEMO_ACCOUNTS": DEMO_ACCOUNTS}

    @app.template_filter("initials")
    def initials(name):
        """'Dr. Ayesha Khan' -> 'AK' (titles ending in a dot are skipped)."""
        words = [w for w in (name or "").split() if not w.endswith(".")] or ["?"]
        return (words[0][0] + (words[-1][0] if len(words) > 1 else "")).upper()

    @app.errorhandler(403)
    def forbidden(_e):
        return render_template("error.html", code=403, title="Access denied",
                               message="You do not have permission to view this page."), 403

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("error.html", code=404, title="Page not found",
                               message="The page you are looking for does not exist."), 404

    # ------------------------------------------------------------ auth (REQ-01, REQ-02)
    @app.route("/")
    def index():
        if not current_user.is_authenticated:
            return redirect(url_for("login"))
        return redirect(url_for(f"{current_user.role}_dashboard"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("index"))
        email = ""
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            user = User.query.filter_by(email=email).first()
            if user and check_password_hash(user.password_hash, password):
                login_user(user)
                flash(f"Welcome, {user.name}", "success")
                return redirect(url_for("index"))
            flash("Invalid email or password", "danger")
        return render_template("login.html", email=email)

    @app.route("/logout")
    def logout():
        logout_user()
        flash("You have been logged out", "info")
        return redirect(url_for("login"))

    @app.route("/change-password", methods=["GET", "POST"])
    @role_required("admin", "teacher", "student")
    def change_password():
        if request.method == "POST":
            old = request.form.get("old_password", "")
            new = request.form.get("new_password", "")
            if not check_password_hash(current_user.password_hash, old):
                flash("Current password is incorrect", "danger")
            elif len(new) < 8:
                flash("Password must be at least 8 characters", "danger")
            else:
                current_user.password_hash = generate_password_hash(new)
                db.session.commit()
                flash("Password changed", "success")
                return redirect(url_for("index"))
        return render_template("change_password.html")

    # ------------------------------------------------------------ demo mode (REQ-18, REQ-19)
    def _require_demo_mode():
        if not app.config["DEMO_MODE"]:
            abort(404)

    @app.route("/demo/switch/<key>", methods=["POST"])
    def demo_switch(key):
        _require_demo_mode()
        account = DEMO_BY_KEY.get(key)
        if account is None:
            abort(404)
        user = User.query.filter_by(email=account["email"]).first()
        if user is None:
            flash("That demo account no longer exists. Reset the demo data.", "warning")
            return redirect(url_for("index"))
        logout_user()
        login_user(user)
        flash(f"Now viewing as {user.name}", "info")
        return redirect(url_for("index"))

    @app.route("/demo/reset", methods=["POST"])
    def demo_reset():
        _require_demo_mode()
        from seed import load_demo_data  # imported here: seed.py imports from this module
        email = current_user.email if current_user.is_authenticated else None
        logout_user()
        load_demo_data()
        user = User.query.filter_by(email=email).first() if email else None
        if user:
            login_user(user)
        flash("Demo data has been reset", "success")
        return redirect(url_for("index"))

    # ------------------------------------------------------------ admin
    @app.route("/admin")
    @role_required("admin")
    def admin_dashboard():
        stats = {
            "students": Student.query.count(),
            "teachers": User.query.filter_by(role="teacher").count(),
            "courses": Course.query.count(),
            "offerings": Offering.query.count(),
        }
        waiting = Offering.query.filter_by(result_status="submitted").all()
        pipeline = {s: Offering.query.filter_by(result_status=s).count()
                    for s in ("draft", "submitted", "published")}
        return render_template("admin/dashboard.html", stats=stats, waiting=waiting,
                               pipeline=pipeline)

    # students (REQ-03)
    @app.route("/admin/students")
    @role_required("admin")
    def admin_students():
        students = Student.query.order_by(Student.roll_no).all()
        return render_template("admin/students.html", students=students)

    @app.route("/admin/students/new", methods=["GET", "POST"])
    @app.route("/admin/students/<int:sid>/edit", methods=["GET", "POST"])
    @role_required("admin")
    def admin_student_form(sid=None):
        student = db.get_or_404(Student, sid) if sid else None
        form = request.form if request.method == "POST" else {
            "name": student.user.name if student else "",
            "email": student.user.email if student else "",
            "roll_no": student.roll_no if student else "",
            "current_semester": student.current_semester if student else 1,
        }
        if request.method == "POST":
            errors = validate_user_fields(form, student.user if student else None,
                                          password_required=student is None)
            roll_no = form.get("roll_no", "").strip().upper()
            if not roll_no:
                errors.append("Roll number is required")
            else:
                existing = Student.query.filter_by(roll_no=roll_no).first()
                if existing and (student is None or existing.id != student.id):
                    errors.append("Roll number already exists")
            sem = form.get("current_semester", "").strip()
            if not sem.isdigit() or not 1 <= int(sem) <= 8:
                errors.append("Semester must be between 1 and 8")
            if errors:
                for e in errors:
                    flash(e, "danger")
            else:
                if student is None:
                    user = User(role="student", password_hash="")
                    student = Student(user=user)
                    db.session.add(student)
                user = student.user
                user.name = form["name"].strip()
                user.email = form["email"].strip().lower()
                if form.get("password"):
                    user.password_hash = generate_password_hash(form["password"])
                student.roll_no = roll_no
                student.current_semester = int(sem)
                db.session.commit()
                flash("Student saved", "success")
                return redirect(url_for("admin_students"))
        return render_template("admin/student_form.html", student=student, form=form)

    @app.route("/admin/students/<int:sid>/delete", methods=["POST"])
    @role_required("admin")
    def admin_student_delete(sid):
        student = db.get_or_404(Student, sid)
        if any(e.offering.result_status == "published" for e in student.enrollments):
            flash("Cannot delete a student with published results", "danger")
        else:
            db.session.delete(student.user)
            db.session.commit()
            flash("Student deleted", "success")
        return redirect(url_for("admin_students"))

    # teachers (REQ-05)
    @app.route("/admin/teachers")
    @role_required("admin")
    def admin_teachers():
        teachers = User.query.filter_by(role="teacher").order_by(User.name).all()
        return render_template("admin/teachers.html", teachers=teachers)

    @app.route("/admin/teachers/new", methods=["GET", "POST"])
    @app.route("/admin/teachers/<int:tid>/edit", methods=["GET", "POST"])
    @role_required("admin")
    def admin_teacher_form(tid=None):
        teacher = db.get_or_404(User, tid) if tid else None
        if teacher and teacher.role != "teacher":
            abort(404)
        form = request.form if request.method == "POST" else {
            "name": teacher.name if teacher else "",
            "email": teacher.email if teacher else "",
        }
        if request.method == "POST":
            errors = validate_user_fields(form, teacher, password_required=teacher is None)
            if errors:
                for e in errors:
                    flash(e, "danger")
            else:
                if teacher is None:
                    teacher = User(role="teacher", password_hash="")
                    db.session.add(teacher)
                teacher.name = form["name"].strip()
                teacher.email = form["email"].strip().lower()
                if form.get("password"):
                    teacher.password_hash = generate_password_hash(form["password"])
                db.session.commit()
                flash("Teacher saved", "success")
                return redirect(url_for("admin_teachers"))
        return render_template("admin/teacher_form.html", teacher=teacher, form=form)

    @app.route("/admin/teachers/<int:tid>/delete", methods=["POST"])
    @role_required("admin")
    def admin_teacher_delete(tid):
        teacher = db.get_or_404(User, tid)
        if teacher.role != "teacher":
            abort(404)
        if teacher.offerings:
            flash("Cannot delete a teacher assigned to a course offering", "danger")
        else:
            db.session.delete(teacher)
            db.session.commit()
            flash("Teacher deleted", "success")
        return redirect(url_for("admin_teachers"))

    # courses (REQ-04)
    @app.route("/admin/courses")
    @role_required("admin")
    def admin_courses():
        courses = Course.query.order_by(Course.code).all()
        return render_template("admin/courses.html", courses=courses)

    @app.route("/admin/courses/new", methods=["GET", "POST"])
    @app.route("/admin/courses/<int:cid>/edit", methods=["GET", "POST"])
    @role_required("admin")
    def admin_course_form(cid=None):
        course = db.get_or_404(Course, cid) if cid else None
        form = request.form if request.method == "POST" else {
            "code": course.code if course else "",
            "title": course.title if course else "",
            "credit_hours": course.credit_hours if course else 3,
        }
        if request.method == "POST":
            errors = []
            code = form.get("code", "").strip().upper()
            title = form.get("title", "").strip()
            ch = form.get("credit_hours", "").strip()
            if not code:
                errors.append("Course code is required")
            else:
                existing = Course.query.filter_by(code=code).first()
                if existing and (course is None or existing.id != course.id):
                    errors.append("Course code already exists")
            if not title:
                errors.append("Course title is required")
            if not ch.isdigit() or not 1 <= int(ch) <= 4:
                errors.append("Credit hours must be between 1 and 4")
            if errors:
                for e in errors:
                    flash(e, "danger")
            else:
                if course is None:
                    course = Course()
                    db.session.add(course)
                course.code, course.title, course.credit_hours = code, title, int(ch)
                db.session.commit()
                flash("Course saved", "success")
                return redirect(url_for("admin_courses"))
        return render_template("admin/course_form.html", course=course, form=form)

    @app.route("/admin/courses/<int:cid>/delete", methods=["POST"])
    @role_required("admin")
    def admin_course_delete(cid):
        course = db.get_or_404(Course, cid)
        if any(o.enrollments for o in course.offerings):
            flash("Cannot delete a course with enrolled students", "danger")
        else:
            for o in course.offerings:
                db.session.delete(o)
            db.session.delete(course)
            db.session.commit()
            flash("Course deleted", "success")
        return redirect(url_for("admin_courses"))

    # offerings + enrollment (REQ-05, REQ-06)
    @app.route("/admin/offerings", methods=["GET", "POST"])
    @role_required("admin")
    def admin_offerings():
        courses = Course.query.order_by(Course.code).all()
        teachers = User.query.filter_by(role="teacher").order_by(User.name).all()
        if request.method == "POST":
            errors = []
            course = db.session.get(Course, request.form.get("course_id", type=int) or 0)
            teacher = db.session.get(User, request.form.get("teacher_id", type=int) or 0)
            semester = request.form.get("semester", "").strip().title()
            if course is None:
                errors.append("Select a course")
            if teacher is None or teacher.role != "teacher":
                errors.append("Select a teacher")
            if not SEMESTER_RE.match(semester):
                errors.append("Semester must look like 'Fall 2026'")
            if not errors and Offering.query.filter_by(course_id=course.id, semester=semester).first():
                errors.append("This course is already offered in that semester")
            if errors:
                for e in errors:
                    flash(e, "danger")
            else:
                db.session.add(Offering(course=course, teacher=teacher, semester=semester))
                db.session.commit()
                flash("Course offering created", "success")
                return redirect(url_for("admin_offerings"))
        offerings = sorted(Offering.query.all(),
                           key=lambda o: (grading.semester_key(o.semester), o.course.code),
                           reverse=True)
        return render_template("admin/offerings.html", offerings=offerings,
                               courses=courses, teachers=teachers)

    @app.route("/admin/offerings/<int:oid>", methods=["GET", "POST"])
    @role_required("admin")
    def admin_offering_detail(oid):
        offering = db.get_or_404(Offering, oid)
        if request.method == "POST":
            if offering.result_status == "published":
                flash("Cannot change enrollments after results are published", "danger")
            else:
                ids = request.form.getlist("student_ids", type=int)
                added = 0
                for sid in ids:
                    if db.session.get(Student, sid) and not Enrollment.query.filter_by(
                            student_id=sid, offering_id=oid).first():
                        db.session.add(Enrollment(student_id=sid, offering_id=oid))
                        added += 1
                db.session.commit()
                flash(f"{added} student(s) enrolled" if added else "No students selected",
                      "success" if added else "warning")
            return redirect(url_for("admin_offering_detail", oid=oid))
        enrolled_ids = {e.student_id for e in offering.enrollments}
        available = [s for s in Student.query.order_by(Student.roll_no).all()
                     if s.id not in enrolled_ids]
        enrollments = sorted(offering.enrollments, key=lambda e: e.student.roll_no)
        return render_template("admin/offering_detail.html", offering=offering,
                               enrollments=enrollments, available=available)

    @app.route("/admin/enrollments/<int:eid>/delete", methods=["POST"])
    @role_required("admin")
    def admin_unenroll(eid):
        enr = db.get_or_404(Enrollment, eid)
        oid = enr.offering_id
        if enr.offering.result_status == "published":
            flash("Cannot change enrollments after results are published", "danger")
        else:
            db.session.delete(enr)
            db.session.commit()
            flash("Student removed from the course", "success")
        return redirect(url_for("admin_offering_detail", oid=oid))

    @app.route("/admin/offerings/<int:oid>/delete", methods=["POST"])
    @role_required("admin")
    def admin_offering_delete(oid):
        offering = db.get_or_404(Offering, oid)
        if offering.enrollments:
            flash("Cannot delete an offering with enrolled students", "danger")
        else:
            db.session.delete(offering)
            db.session.commit()
            flash("Course offering deleted", "success")
        return redirect(url_for("admin_offerings"))

    # results review (REQ-13)
    @app.route("/admin/results")
    @role_required("admin")
    def admin_results():
        offerings = sorted(Offering.query.all(),
                           key=lambda o: ({"submitted": 0, "draft": 1, "published": 2}[o.result_status],
                                          o.semester, o.course.code))
        return render_template("admin/results.html", offerings=offerings)

    @app.route("/admin/offerings/<int:oid>/publish", methods=["POST"])
    @role_required("admin")
    def admin_publish(oid):
        offering = db.get_or_404(Offering, oid)
        if offering.result_status != "submitted":
            flash("Only submitted results can be published", "danger")
        else:
            offering.result_status = "published"
            db.session.commit()
            flash(f"{offering.course.code} ({offering.semester}) results published", "success")
        return redirect(request.referrer or url_for("admin_results"))

    @app.route("/admin/offerings/<int:oid>/send-back", methods=["POST"])
    @role_required("admin")
    def admin_send_back(oid):
        offering = db.get_or_404(Offering, oid)
        if offering.result_status != "submitted":
            flash("Only submitted results can be sent back", "danger")
        else:
            offering.result_status = "draft"
            db.session.commit()
            flash(f"{offering.course.code} results sent back to the teacher", "info")
        return redirect(request.referrer or url_for("admin_results"))

    @app.route("/admin/students/<int:sid>/transcript")
    @role_required("admin")
    def admin_student_transcript(sid):
        student = db.get_or_404(Student, sid)
        return render_template("student/transcript.html", student=student,
                               record=student_record(student))

    # ------------------------------------------------------------ teacher (REQ-07 to REQ-10)
    @app.route("/teacher")
    @role_required("teacher")
    def teacher_dashboard():
        offerings = sorted(current_user.offerings,
                           key=lambda o: (grading.semester_key(o.semester), o.course.code),
                           reverse=True)
        return render_template("teacher/dashboard.html", offerings=offerings)

    @app.route("/teacher/offerings/<int:oid>/marks", methods=["GET", "POST"])
    @role_required("teacher")
    def teacher_marks(oid):
        offering = db.get_or_404(Offering, oid)
        if offering.teacher_id != current_user.id:
            abort(403)
        enrollments = sorted(offering.enrollments, key=lambda e: e.student.roll_no)
        values, errors = {}, {}
        locked = offering.result_status != "draft"

        if request.method == "POST":
            if locked:
                flash("Results are locked and cannot be edited", "danger")
                return redirect(url_for("teacher_marks", oid=oid))
            action = request.form.get("action", "save")
            parsed, missing = {}, False
            for enr in enrollments:
                raw = {c: request.form.get(f"{c}_{enr.id}", "").strip() for c in COMPONENTS}
                values[enr.id] = raw
                if all(v == "" for v in raw.values()):
                    missing = True
                    parsed[enr.id] = {c: None for c in COMPONENTS}
                    continue
                row_errors, nums = [], {}
                for comp, text in raw.items():
                    if text == "":
                        row_errors.append(f"{grading.COMPONENT_LABEL[comp]}: Enter a number")
                        continue
                    try:
                        nums[comp] = grading.validate_component(comp, text)
                    except ValueError as exc:
                        row_errors.append(str(exc))
                if row_errors:
                    errors[enr.id] = row_errors
                else:
                    parsed[enr.id] = nums
            if errors:
                flash("Some marks are invalid. Fix the highlighted rows; nothing was saved.", "danger")
            elif action == "submit" and (missing or not enrollments):
                flash("Enter marks for all students before submitting", "danger")
            else:
                for enr in enrollments:
                    mark = enr.mark or Mark(enrollment=enr)
                    db.session.add(mark)
                    apply_marks(mark, parsed[enr.id])
                if action == "submit":
                    offering.result_status = "submitted"
                    flash("Results submitted to admin for publishing", "success")
                else:
                    flash("Marks saved", "success")
                db.session.commit()
                return redirect(url_for("teacher_marks", oid=oid))
        else:
            for enr in enrollments:
                m = enr.mark
                values[enr.id] = {c: ("" if not m or getattr(m, c) is None
                                      else f"{getattr(m, c):g}") for c in COMPONENTS}
        return render_template("teacher/marks.html", offering=offering, enrollments=enrollments,
                               values=values, errors=errors, locked=locked,
                               scale=grading.GRADE_SCALE)

    # ------------------------------------------------------------ student (REQ-14, REQ-15)
    def _current_student():
        if not current_user.student:
            abort(403)
        return current_user.student

    @app.route("/student")
    @role_required("student")
    def student_dashboard():
        student = _current_student()
        record = student_record(student)
        return render_template("student/dashboard.html", student=student, record=record,
                               latest=record[-1] if record else None)

    @app.route("/student/results")
    @role_required("student")
    def student_results():
        student = _current_student()
        return render_template("student/results.html", student=student,
                               record=list(reversed(student_record(student))))

    @app.route("/student/transcript")
    @role_required("student")
    def student_transcript():
        student = _current_student()
        return render_template("student/transcript.html", student=student,
                               record=student_record(student))


if __name__ == "__main__":
    # Demo mode is on for local runs so the instructor demo needs no typing.
    # Turn it off with:  SRMS_DEMO_MODE=0 python app.py
    demo = os.environ.get("SRMS_DEMO_MODE", "1") != "0"
    create_app({"DEMO_MODE": demo}).run(debug=True)
