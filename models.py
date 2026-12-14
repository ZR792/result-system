"""Database tables (SRS section 5, Data Requirements)."""
from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(10), nullable=False)  # admin / teacher / student

    student = db.relationship("Student", back_populates="user", uselist=False,
                              cascade="all, delete-orphan")
    offerings = db.relationship("Offering", back_populates="teacher")


class Student(db.Model):
    __tablename__ = "students"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    roll_no = db.Column(db.String(20), unique=True, nullable=False)
    current_semester = db.Column(db.Integer, nullable=False, default=1)

    user = db.relationship("User", back_populates="student")
    enrollments = db.relationship("Enrollment", back_populates="student",
                                  cascade="all, delete-orphan")


class Course(db.Model):
    __tablename__ = "courses"
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    title = db.Column(db.String(120), nullable=False)
    credit_hours = db.Column(db.Integer, nullable=False)

    offerings = db.relationship("Offering", back_populates="course")


class Offering(db.Model):
    """A course taught in one semester by one teacher. Holds the result status."""
    __tablename__ = "offerings"
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id"), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    semester = db.Column(db.String(20), nullable=False)
    result_status = db.Column(db.String(10), nullable=False, default="draft")

    course = db.relationship("Course", back_populates="offerings")
    teacher = db.relationship("User", back_populates="offerings")
    enrollments = db.relationship("Enrollment", back_populates="offering",
                                  cascade="all, delete-orphan")

    __table_args__ = (db.UniqueConstraint("course_id", "semester", name="uq_course_semester"),)


class Enrollment(db.Model):
    __tablename__ = "enrollments"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("students.id"), nullable=False)
    offering_id = db.Column(db.Integer, db.ForeignKey("offerings.id"), nullable=False)

    student = db.relationship("Student", back_populates="enrollments")
    offering = db.relationship("Offering", back_populates="enrollments")
    mark = db.relationship("Mark", back_populates="enrollment", uselist=False,
                           cascade="all, delete-orphan")

    __table_args__ = (db.UniqueConstraint("student_id", "offering_id", name="uq_enrollment"),)


class Mark(db.Model):
    __tablename__ = "marks"
    id = db.Column(db.Integer, primary_key=True)
    enrollment_id = db.Column(db.Integer, db.ForeignKey("enrollments.id"),
                              nullable=False, unique=True)
    quiz = db.Column(db.Float)
    assignment = db.Column(db.Float)
    midterm = db.Column(db.Float)
    final = db.Column(db.Float)
    total = db.Column(db.Integer)
    grade = db.Column(db.String(3))
    grade_points = db.Column(db.Float)

    enrollment = db.relationship("Enrollment", back_populates="mark")

    @property
    def complete(self):
        return None not in (self.quiz, self.assignment, self.midterm, self.final)
