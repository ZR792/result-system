"""Reset the database and load demo data (SRS appendix: test data).

Run:  python seed.py
Includes boundary totals on purpose (49, 50, 84, 85, 100) and one student
whose CGPA falls below 2.00, so every business rule can be demonstrated.

The tables are emptied and refilled rather than deleting app.db, so this also
works while the app is running. In demo mode the app calls load_demo_data()
for its "Reset demo data" button (REQ-19).
"""
from werkzeug.security import generate_password_hash

from models import Course, Enrollment, Mark, Offering, Student, User, db


def split(total):
    """Turn a target total into valid quiz/assignment/midterm/final marks."""
    quiz = min(10, round(total * 0.1))
    assignment = min(10, round(total * 0.1))
    midterm = min(30, round(total * 0.3))
    final = total - quiz - assignment - midterm
    return {"quiz": quiz, "assignment": assignment, "midterm": midterm, "final": final}


def load_demo_data():
    """Drop every table, recreate it and load the demo data. Needs an app context."""
    from app import apply_marks  # imported here: app.py imports this module lazily too

    db.session.remove()
    db.drop_all()
    db.create_all()

    pw = generate_password_hash
    admin = User(name="System Admin", email="admin@test.com", role="admin",
                 password_hash=pw("admin123"))
    t1 = User(name="Dr. Ayesha Khan", email="ayesha@test.com", role="teacher",
              password_hash=pw("teacher123"))
    t2 = User(name="Mr. Bilal Ahmed", email="bilal@test.com", role="teacher",
              password_hash=pw("teacher123"))
    db.session.add_all([admin, t1, t2])

    courses = {
        "CS101": Course(code="CS101", title="Programming Fundamentals", credit_hours=4),
        "CS201": Course(code="CS201", title="Data Structures", credit_hours=3),
        "SE301": Course(code="SE301", title="Software Verification and Validation", credit_hours=3),
        "CS301": Course(code="CS301", title="Database Systems", credit_hours=3),
        "CS302L": Course(code="CS302L", title="Database Systems Lab", credit_hours=1),
    }
    db.session.add_all(courses.values())

    names = ["Ali Raza", "Sana Iqbal", "Hamza Sheikh", "Fatima Noor", "Usman Tariq",
             "Mahnoor Ali", "Bilal Hussain", "Zara Ahmed", "Hassan Javed", "Areeba Khan"]
    students = []
    for i, name in enumerate(names, start=1):
        user = User(name=name, email=f"student{i}@test.com", role="student",
                    password_hash=pw("student123"))
        students.append(Student(user=user, roll_no=f"SE-{i:03d}", current_semester=5))
    db.session.add_all(students)

    offerings = {
        "CS101": Offering(course=courses["CS101"], teacher=t1, semester="Spring 2026", result_status="submitted"),
        "CS201": Offering(course=courses["CS201"], teacher=t2, semester="Spring 2026", result_status="submitted"),
        "SE301": Offering(course=courses["SE301"], teacher=t1, semester="Fall 2026", result_status="submitted"),
        "CS301": Offering(course=courses["CS301"], teacher=t2, semester="Fall 2026", result_status="submitted"),
        "CS302L": Offering(course=courses["CS302L"], teacher=t2, semester="Fall 2026", result_status="draft"),
    }
    db.session.add_all(offerings.values())

    # Target totals per student, in the order of `names`.
    # Student 10 (Areeba) is low on purpose -> CGPA below 2.00 -> Probation.
    # Student 3 (Hamza) gets an F with a good CGPA -> Warning.
    totals = {
        "CS101": [100, 85, 84, 72, 66, 59, 50, 91, 78, 45],
        "CS201": [92, 80, 75, 68, 62, 55, 49, 88, 70, 40],
        "SE301": [95, 86, 49, 74, 64, 61, 58, 85, 79, 48],
        "CS301": [89, 82, 77, 71, 67, 57, 53, 90, 73, 52],
        "CS302L": [96, 81, None, None, 60, None, None, 87, None, None],
    }
    for code, row in totals.items():
        for student, total in zip(students, row):
            enr = Enrollment(student=student, offering=offerings[code])
            db.session.add(enr)
            if total is not None:
                mark = Mark(enrollment=enr)
                db.session.add(mark)
                apply_marks(mark, split(total))

    # Publish in order: Spring 2026 fully, Fall 2026 except one left "submitted"
    # (SE301) for the admin to publish live, and CS302L left in "draft"
    # for the teacher to finish during the demo.
    for code in ("CS101", "CS201", "CS301"):
        offerings[code].result_status = "published"
    db.session.commit()


def run():
    from app import BASE_DIR, create_app
    import os

    app = create_app()
    with app.app_context():
        load_demo_data()
    print("Database ready:", os.path.join(BASE_DIR, "app.db"))
    print("  Admin   admin@test.com    / admin123")
    print("  Teacher ayesha@test.com   / teacher123   (CS101, SE301)")
    print("  Teacher bilal@test.com    / teacher123   (CS201, CS301, CS302L)")
    print("  Student student1@test.com / student123   (student1 ... student10)")


if __name__ == "__main__":
    run()
