# Software Requirements Specification (SRS)

## Student Result Management System

> *[ Insert university logo here ]*

**SINDH MADRESSATUL ISLAM UNIVERSITY**<br>
Department of Software Engineering<br>
**Software Verification and Validation**

| | |
|---|---|
| **Course:** | Software Verification and Validation |
| **Submitted to:** | ______________________ |
| **Submitted by:** | ______________________<br>______________________<br>______________________ |
| **Program:** | BS Software Engineering |
| **Version:** | 1.0 |
| **Date:** | 15 December 2026 |

---

## Table of Contents

- [1.0 Introduction](#10-introduction)
  - [1.1 Purpose](#11-purpose)
  - [1.2 Scope](#12-scope)
  - [1.3 Definitions, Acronyms and Abbreviations](#13-definitions-acronyms-and-abbreviations)
  - [1.4 References](#14-references)
  - [1.5 Document Overview](#15-document-overview)
- [2.0 Overall Description](#20-overall-description)
  - [2.1 Product Perspective](#21-product-perspective)
  - [2.2 Product Functions](#22-product-functions)
  - [2.3 User Classes and Characteristics](#23-user-classes-and-characteristics)
  - [2.4 Operating Environment](#24-operating-environment)
  - [2.5 Design and Implementation Constraints](#25-design-and-implementation-constraints)
  - [2.6 Assumptions and Dependencies](#26-assumptions-and-dependencies)
- [3.0 Functional Requirements](#30-functional-requirements)
  - [3.1 Authentication and Access Control](#31-authentication-and-access-control)
  - [3.2 Admin: Master Data Management](#32-admin-master-data-management)
  - [3.3 Teacher: Marks Entry](#33-teacher-marks-entry)
  - [3.4 Result Calculation](#34-result-calculation)
  - [3.5 Result Lifecycle and Student Access](#35-result-lifecycle-and-student-access)
  - [3.6 Business Rules](#36-business-rules)
  - [3.7 Demo Mode](#37-demo-mode)
- [4.0 External Interface Requirements](#40-external-interface-requirements)
  - [4.1 User Interfaces](#41-user-interfaces)
  - [4.2 Software Interfaces](#42-software-interfaces)
  - [4.3 Hardware and Communication Interfaces](#43-hardware-and-communication-interfaces)
- [5.0 Data Requirements](#50-data-requirements)
- [6.0 Non-Functional Requirements](#60-non-functional-requirements)
- [7.0 Validation Rules and Error Messages](#70-validation-rules-and-error-messages)
- [8.0 Use Cases](#80-use-cases)
  - [8.1 UC-01 Enter and Submit Marks](#81-uc-01-enter-and-submit-marks)
  - [8.2 UC-02 Review and Publish Results](#82-uc-02-review-and-publish-results)
  - [8.3 UC-03 View Results and Transcript](#83-uc-03-view-results-and-transcript)
- [9.0 Verification and Traceability](#90-verification-and-traceability)
- [10.0 Appendix: Running the System](#100-appendix-running-the-system)

---

## 1.0 Introduction

### 1.1 Purpose

This Software Requirements Specification (SRS) defines the functional and non-functional requirements of the **Student Result Management System (SRMS)**. It is the baseline for design, implementation and, above all, verification and validation: every requirement has a unique ID so that test cases can be traced back to it. The intended readers are the project team, the course instructor and anyone who tests the system.

### 1.2 Scope

SRMS is a web-based system for a university department. Administrators register students, teachers and courses, create course offerings for a semester and enroll students. Teachers enter assessment marks for their own courses. The system calculates totals, letter grades, grade points, semester GPA, cumulative GPA (CGPA) and academic status automatically, and controls when results become visible to students through a Draft, Submitted and Published lifecycle. Students view their own published results and print a transcript.

The following are **out of scope** for this version: online admission, fee management, attendance, email or SMS notifications, password reset by email, course repeats or grade improvement, file uploads and a mobile app.

### 1.3 Definitions, Acronyms and Abbreviations

| Term | Meaning |
|---|---|
| SRMS | Student Result Management System, the system specified here |
| Admin | Department staff member who manages master data and publishes results |
| Course | A subject in the catalogue, e.g. SE301 Software Verification and Validation, with fixed credit hours |
| Offering | A course taught in one semester by one teacher, e.g. SE301 in Fall 2026 |
| Enrollment | A student registered in one offering |
| Credit hours (Cr) | Weight of a course in GPA calculation, 1 to 4 |
| GPA | Grade Point Average for one semester, weighted by credit hours |
| CGPA | Cumulative GPA over all published semesters |
| Result status | Lifecycle state of an offering's results: Draft, Submitted or Published |
| REQ / BR / NFR | Functional requirement / business rule / non-functional requirement IDs |
| V&V | Verification and Validation |

### 1.4 References

- IEEE Std 830-1998, Recommended Practice for Software Requirements Specifications.
- ISO/IEC/IEEE 29148:2018, Systems and software engineering — Life cycle processes — Requirements engineering.
- Software Verification and Validation course material, Fall 2026.

### 1.5 Document Overview

Section 2 describes the product as a whole. Section 3 lists the functional requirements and the business rules that drive every calculation. Section 4 covers the interfaces, section 5 the data, section 6 the non-functional requirements and section 7 the validation rules. Section 8 gives the main use cases, and section 9 shows how each requirement is verified.

## 2.0 Overall Description

### 2.1 Product Perspective

SRMS is a new, self-contained web application. It follows a three-layer structure: a browser-based presentation layer (HTML pages styled with Bootstrap), an application layer (Python Flask) that handles requests, access control and validation, and a data layer (SQLite database). All grading rules are kept in a separate module, grading.py, with no web code inside, so they can be unit tested on their own.

### 2.2 Product Functions

- Log in and out, with a separate dashboard per role, and change password.
- Manage students, teachers and courses (add, edit, delete).
- Create course offerings and enroll students in them.
- Enter, validate and save marks for four assessment components.
- Calculate total, grade, grade points, GPA, CGPA and academic status automatically.
- Move results through Draft, Submitted and Published, with locking.
- Show students their own published results and a printable transcript.
- In demo mode, switch between demo accounts with one click and reset the demo data.

### 2.3 User Classes and Characteristics

| User class | Description | Main tasks |
|---|---|---|
| Admin | Department office staff; comfortable with web forms | Manage students, teachers, courses, offerings and enrollments; review and publish results |
| Teacher | Faculty member; uses the system mainly at the end of each semester | Enter marks for assigned courses; submit results |
| Student | Enrolled undergraduate; may use a phone or laptop | View published results, GPA, CGPA, status and transcript |

### 2.4 Operating Environment

- Server: any machine with Python 3.10 or later (Windows, macOS or Linux).
- Database: SQLite 3 (single file, app.db, no separate database server).
- Client: a current version of Chrome, Edge or Firefox, on desktop or mobile.

### 2.5 Design and Implementation Constraints

- Backend in Python with the Flask framework; data access through Flask-SQLAlchemy.
- All calculations must run on the server. Any calculation shown in the browser is a preview only.
- Business rules (section 3.6) must not be changed without updating this SRS and the related test cases.
- The project must be built and tested within the course deadline, so scope is fixed to this document.
- Demo mode (section 3.7) bypasses passwords and must be switched off (`SRMS_DEMO_MODE=0`) anywhere other than a local demonstration.

### 2.6 Assumptions and Dependencies

- Each user has exactly one role, and each student has one unique roll number.
- Each offering is taught by one teacher; a course is offered at most once per semester.
- Assessment weights are the same for every course: quiz 10, assignment 10, midterm 30, final 50.
- Page styling loads Bootstrap, Bootstrap Icons and the Inter font from a CDN; without internet the pages work but look plain.

## 3.0 Functional Requirements

Priority uses MoSCoW: **Must** requirements are needed for the system to be accepted; **Should** requirements are important but not critical.

### 3.1 Authentication and Access Control

| ID | Requirement | Priority |
|---|---|---|
| REQ-01 | The system shall let a user log in with email and password. Wrong credentials shall show "Invalid email or password" and grant no access. | Must |
| REQ-02 | After login, the system shall send each user to the dashboard of their role (Admin, Teacher or Student). | Must |
| REQ-16 | The system shall check the user's role on the server for every page. A logged-in user opening a page of another role shall get a 403 "Access denied" page; a user who is not logged in shall be sent to the login page. | Must |
| REQ-17 | The system shall let any user change their password after entering the current one. The new password must have at least 8 characters. | Should |

### 3.2 Admin: Master Data Management

| ID | Requirement | Priority |
|---|---|---|
| REQ-03 | The Admin shall add, edit and delete students (name, email, roll number, current semester 1 to 8, password). Email and roll number must be unique. A student with published results cannot be deleted. | Must |
| REQ-04 | The Admin shall add, edit and delete courses (code, title, credit hours 1 to 4). Course codes must be unique. A course with enrolled students cannot be deleted. Deleting a course also deletes its offerings, which have no enrolled students at that point. | Must |
| REQ-05 | The Admin shall add, edit and delete teachers (name, email, password), and create and delete course offerings. An offering is created by choosing a course, a teacher and a semester (format "Fall 2026"); it cannot be edited afterwards. The same course cannot be offered twice in one semester. A teacher assigned to an offering cannot be deleted, and an offering with enrolled students cannot be deleted. | Must |
| REQ-06 | The Admin shall enroll students in an offering and remove them. Enrollments cannot change after the offering's results are published. | Must |

### 3.3 Teacher: Marks Entry

| ID | Requirement | Priority |
|---|---|---|
| REQ-07 | A teacher shall see only the offerings assigned to them. Opening another teacher's offering shall return 403. | Must |
| REQ-08 | The teacher shall enter, for each enrolled student, marks for quiz (out of 10), assignment (10), midterm (30) and final (50), and save them as a draft. Decimal marks are allowed. | Must |
| REQ-09 | The system shall validate every component against BR-01. If any value is invalid, the system shall show the error beside the student's row, keep everything the teacher typed and save nothing. | Must |
| REQ-10 | When all four components are present, the system shall calculate the total, letter grade and grade points automatically (BR-02, BR-03). The page shall also show a live preview while typing. | Must |

### 3.4 Result Calculation

| ID | Requirement | Priority |
|---|---|---|
| REQ-11 | The system shall calculate each student's semester GPA (BR-04) and CGPA (BR-05) from published results only. | Must |
| REQ-12 | The system shall assign each student an academic status of Good Standing, Warning or Probation after every published semester (BR-06). | Must |

### 3.5 Result Lifecycle and Student Access

| ID | Requirement | Priority |
|---|---|---|
| REQ-13 | Each offering's results shall follow BR-07: the teacher submits a complete Draft; the Admin either publishes it or sends it back to Draft. Submitted and Published results cannot be edited by the teacher, and only Submitted results can be published. | Must |
| REQ-14 | A student shall see only their own results, and only for published offerings: marks per component, total, grade, grade points, GPA, CGPA and status. | Must |
| REQ-15 | A student shall view and print a transcript listing every published semester with its courses, GPA and CGPA. The Admin shall view the transcript of any student. | Should |

### 3.6 Business Rules

These rules are implemented exactly as written in grading.py. They are the main source of boundary-value and decision-table test cases.

#### BR-01 Assessment components

| Component | Minimum | Maximum |
|---|---|---|
| Quiz | 0 | 10 |
| Assignment | 0 | 10 |
| Midterm | 0 | 30 |
| Final | 0 | 50 |
| **Total** | **0** | **100** |

Values must be numbers (decimals allowed). Empty, non-numeric, negative, above-maximum, "NaN" and "Infinity" values are rejected.

#### BR-02 Total marks

Total = quiz + assignment + midterm + final, rounded to a whole number with 0.5 always rounding up. For example, 84.5 becomes 85 (grade A) and 49.5 becomes 50 (pass).

#### BR-03 Grading scale

| Total marks | Grade | Grade points |
|---|---|---|
| 85 – 100 | A | 4.00 |
| 80 – 84 | A- | 3.67 |
| 75 – 79 | B+ | 3.33 |
| 71 – 74 | B | 3.00 |
| 68 – 70 | B- | 2.67 |
| 64 – 67 | C+ | 2.33 |
| 61 – 63 | C | 2.00 |
| 58 – 60 | C- | 1.67 |
| 55 – 57 | D+ | 1.33 |
| 50 – 54 | D | 1.00 |
| 0 – 49 | F | 0.00 |

#### BR-04 Semester GPA

GPA = Σ (grade points × credit hours) ÷ Σ credit hours, over the student's published courses in that semester, rounded to 2 decimal places (half up). A semester with no published courses is not shown to the student and has no GPA. If the calculation is given an empty list of courses, it returns 0.00 rather than failing.

#### BR-05 CGPA

CGPA uses the same formula over every published course in every semester up to and including the current one, rounded to 2 decimal places. Semesters are ordered Spring, Summer, Fall within a year.

#### BR-06 Academic status (decision table)

| Condition / Action | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| C1: CGPA ≥ 2.00 | Y | Y | N | N |
| C2: Any F in this semester | N | Y | N | Y |
| **Status** | Good Standing | Warning | Probation | Probation |

#### BR-07 Result lifecycle

| From | Event | Actor | To | Guard |
|---|---|---|---|---|
| (new) | Offering created | Admin | Draft | — |
| Draft | Save draft | Teacher | Draft | All entered values valid |
| Draft | Submit results | Teacher | Submitted | Every enrolled student has all four marks |
| Submitted | Send back | Admin | Draft | — |
| Submitted | Publish | Admin | Published | — |
| Published | Any edit | Anyone | Published | Rejected: results are locked |

### 3.7 Demo Mode

Demo mode exists so the whole system can be shown in one sitting without typing passwords or re-creating data. It is **off by default**; running the application with `python app.py` turns it on, and setting `SRMS_DEMO_MODE=0` turns it off. When it is off, every demo page returns 404 and nothing about it appears in the interface.

| ID | Requirement | Priority |
|---|---|---|
| REQ-18 | In demo mode, the login page and the sidebar shall list the demo accounts (one admin, two teachers and three students with different academic statuses). Selecting one shall log in as that user without a password and show "Now viewing as &lt;name&gt;". If the account no longer exists, the system shall show "That demo account no longer exists. Reset the demo data." | Should |
| REQ-19 | In demo mode, a "Reset demo data" button shall delete all data and reload the original demo data (section 10), then keep the user logged in as the same account if it still exists, showing "Demo data has been reset". | Should |

## 4.0 External Interface Requirements

### 4.1 User Interfaces

After login, every page uses the same layout: a sidebar with the role's menu, Change password and Log out (a slide-out menu on phones), and a top bar showing the page name, a light/dark theme switch (remembered in the browser; printing always uses the light theme) and the user's name and role. In demo mode the sidebar also holds the demo panel (section 3.7). Messages appear as coloured alerts at the top of the page: green for success, red for errors, blue for information (for example after logging out or sending results back to a teacher) and yellow for warnings (for example when no students were selected for enrollment). Alerts can be closed and are not printed. Tables show an empty-state message when there is no data, and the Students, Teachers, Courses and Offerings lists have a search box that filters rows as the user types.

| Role | Page | Purpose |
|---|---|---|
| All | Login | Email and password form; in demo mode, one-click demo accounts |
| All | Change password | Current and new password |
| All | 403 / 404 | Access denied / page not found, with a link back to the dashboard |
| Admin | Dashboard | Counts of students, teachers, courses and offerings; results waiting to be published; number of offerings in Draft, Submitted and Published |
| Admin | Students, Teachers, Courses | Lists with Add, Edit and Delete |
| Admin | Offerings | Create an offering; list all offerings with result status |
| Admin | Offering detail | Marks of all enrolled students; enroll or remove students; Publish or Send back |
| Admin | Results review | All offerings sorted with Submitted first |
| Teacher | My courses | Cards for each assigned offering with status and how many students have all four marks |
| Teacher | Marks entry | Grading scale, one row per student with four inputs, live total and grade; Save draft and Submit |
| Student | Dashboard | Latest GPA, CGPA, credit hours completed, status badge, latest semester's grades and GPA by semester |
| Student | My results | Every published semester with component marks, grade and grade points |
| Student | Transcript | Printable summary of all published semesters |

### 4.2 Software Interfaces

| Component | Version | Use |
|---|---|---|
| Python | 3.10+ | Runtime |
| Flask | 3.x | Web framework, routing, templates (Jinja2) |
| Flask-SQLAlchemy | 3.1+ | Database access (ORM) |
| Flask-Login | 0.6+ | Login sessions |
| Werkzeug security | bundled with Flask | Password hashing |
| SQLite | 3 | Data storage |
| Bootstrap | 5.3 (CDN) | Page layout, styling and the light/dark theme |
| Bootstrap Icons | 1.11 (CDN) | Interface icons |
| Inter | 5 (CDN, @fontsource-variable) | Interface font |
| PyTest | 8.x | Automated unit and integration tests |

### 4.3 Hardware and Communication Interfaces

No special hardware is needed. The application communicates with browsers over HTTP on port 5000 during development. In production it would run behind HTTPS.

## 5.0 Data Requirements

The database has six tables. Grade, grade points and total are stored when marks are saved, but they are always produced by grading.py, never typed by a user. GPA, CGPA and status are calculated on request.

| Table | Fields | Constraints |
|---|---|---|
| users | id, name, email, password_hash, role | email unique; role ∈ {admin, teacher, student} |
| students | id, user_id, roll_no, current_semester | roll_no unique; one student per user |
| courses | id, code, title, credit_hours | code unique; credit_hours 1–4 |
| offerings | id, course_id, teacher_id, semester, result_status | (course_id, semester) unique; status ∈ {draft, submitted, published} |
| enrollments | id, student_id, offering_id | (student_id, offering_id) unique |
| marks | id, enrollment_id, quiz, assignment, midterm, final, total, grade, grade_points | one row per enrollment; components within BR-01 |

Relationships: a user may be a student (1:1); a teacher teaches many offerings (1:N); a course has many offerings (1:N); an offering has many enrollments (1:N); a student has many enrollments (1:N); an enrollment has at most one marks row (1:1).

## 6.0 Non-Functional Requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-01 | Security | Passwords shall be stored only as salted hashes. Role checks shall run on the server for every request, so hiding a button is never the only protection. Demo mode, which skips passwords, is off unless explicitly turned on. |
| NFR-02 | Data integrity | Unique constraints shall prevent duplicate emails, roll numbers, course codes, offerings per semester and enrollments. |
| NFR-03 | Reliability | All totals, grades and GPAs shall be recalculated on the server. A failed form submission shall save nothing (all or nothing). |
| NFR-04 | Usability | Every task shall be reachable within 3 clicks of the user's dashboard. Error messages shall say what is wrong and keep the user's input. |
| NFR-05 | Performance | Each page shall load within 2 seconds on a typical laptop with the demo data (10 students, 5 courses). |
| NFR-06 | Maintainability | Business rules shall live in one module (grading.py) with no web code, so a rule change touches one file. |
| NFR-07 | Portability | The system shall run on Windows, macOS and Linux with three commands and no database server. |
| NFR-08 | Testability | Every Must requirement shall have at least one automated or documented manual test (section 9). |

## 7.0 Validation Rules and Error Messages

| Field / action | Rule | Message shown |
|---|---|---|
| Login | Email and password match a user | Invalid email or password |
| Name (student, teacher) | Required | Name is required |
| Email | Valid format and unique | Enter a valid email / Email already exists |
| Password (new student or teacher; optional on edit) | At least 8 characters | Password must be at least 8 characters |
| Roll number | Required and unique | Roll number is required / Roll number already exists |
| Current semester | Whole number 1–8 | Semester must be between 1 and 8 |
| Course code | Required and unique | Course code is required / Course code already exists |
| Course title | Required | Course title is required |
| Credit hours | Whole number 1–4 | Credit hours must be between 1 and 4 |
| Offering course | An existing course is selected | Select a course |
| Offering teacher | An existing teacher is selected | Select a teacher |
| Offering semester | Spring / Summer / Fall + year | Semester must look like 'Fall 2026' |
| Create offering | Course not already offered in that semester | This course is already offered in that semester |
| Enroll students | At least one student selected | No students selected |
| Enroll / remove student | Offering not Published | Cannot change enrollments after results are published |
| Quiz | Number 0–10 | Quiz marks must be between 0 and 10 |
| Assignment | Number 0–10 | Assignment marks must be between 0 and 10 |
| Midterm | Number 0–30 | Midterm marks must be between 0 and 30 |
| Final | Number 0–50 | Final marks must be between 0 and 50 |
| Any marks field | Numeric (not text, NaN or Infinity) | Enter a number |
| Any marks field | Not empty when the row has other marks | &lt;Component&gt;: Enter a number (e.g. "Quiz: Enter a number") |
| Save or submit marks | Every row valid; otherwise nothing is saved | Some marks are invalid. Fix the highlighted rows; nothing was saved. |
| Submit results | All enrolled students have all four marks | Enter marks for all students before submitting |
| Edit after submit | Status must be Draft | Results are locked and cannot be edited |
| Publish | Status must be Submitted | Only submitted results can be published |
| Send back | Status must be Submitted | Only submitted results can be sent back |
| Delete student | No published results | Cannot delete a student with published results |
| Delete course | No enrolled students | Cannot delete a course with enrolled students |
| Delete teacher | Not assigned to an offering | Cannot delete a teacher assigned to a course offering |
| Delete offering | No enrolled students | Cannot delete an offering with enrolled students |
| Demo account switch | The demo account still exists | That demo account no longer exists. Reset the demo data. |
| Change password: current | Matches the stored password | Current password is incorrect |
| Change password: new | At least 8 characters | Password must be at least 8 characters |

## 8.0 Use Cases

### 8.1 UC-01 Enter and Submit Marks

| Item | Description |
|---|---|
| Actor | Teacher |
| Precondition | Teacher is logged in; the offering is assigned to them and is in Draft |
| Main flow | 1. Teacher opens My courses and selects the offering.<br>2. System lists enrolled students with four input boxes each.<br>3. Teacher types marks; system previews total and grade.<br>4. Teacher clicks Submit results and confirms.<br>5. System validates, saves, calculates grades and sets status to Submitted. |
| Alternate flows | 3a. Teacher clicks Save draft: marks are saved, status stays Draft.<br>5a. A value is invalid: errors appear beside the row, nothing is saved.<br>5b. A student has no marks: "Enter marks for all students before submitting". |
| Postcondition | Results are Submitted and locked for the teacher |
| Requirements | REQ-07, REQ-08, REQ-09, REQ-10, REQ-13 |

### 8.2 UC-02 Review and Publish Results

| Item | Description |
|---|---|
| Actor | Admin |
| Precondition | Admin is logged in; an offering is Submitted |
| Main flow | 1. Admin sees the offering under "Results waiting to be published".<br>2. Admin opens it and checks the marks.<br>3. Admin clicks Publish.<br>4. System sets status to Published; students can now see the results. |
| Alternate flows | 3a. Admin clicks Send back to draft: status returns to Draft and the teacher can edit again. |
| Postcondition | Results are Published and locked for everyone |
| Requirements | REQ-13, REQ-14 |

### 8.3 UC-03 View Results and Transcript

| Item | Description |
|---|---|
| Actor | Student |
| Precondition | Student is logged in |
| Main flow | 1. Student opens the dashboard: latest GPA, CGPA and status are shown.<br>2. Student opens My results to see all published semesters.<br>3. Student opens Transcript and clicks Print. |
| Alternate flows | 1a. No published results: the system shows "No published results yet". |
| Postcondition | None (read only) |
| Requirements | REQ-11, REQ-12, REQ-14, REQ-15 |

## 9.0 Verification and Traceability

Each requirement is verified by automated PyTest tests (tests/test_grading.py for business rules, tests/test_app.py for system behaviour through the web layer, tests/test_demo.py for demo mode) or by a documented manual test. The current suite has **167 automated test cases, all passing**. The matrix below links each requirement to its tests and the technique used.

| Req. | Verified by | Technique |
|---|---|---|
| REQ-01 | test_login_success…, test_login_wrong_password, test_login_unknown_email | Equivalence partitioning |
| REQ-02 | test_login_success_redirects_to_role_dashboard | System test |
| REQ-03 | test_duplicate_roll_number_rejected, test_invalid_email_rejected, test_student_semester_boundaries (0,1,8,9,x,empty), test_admin_edits_student_keeps_password, test_cannot_delete_student_with_published_results, test_delete_student_without_published_results, test_roll_number_required | BVA, EP, negative testing |
| REQ-04 | test_course_credit_hours_boundaries (0,1,4,5,x), test_duplicate_course_code_rejected, test_cannot_delete_course_with_enrollments, test_delete_course_also_deletes_its_empty_offerings, test_course_code_and_title_required | BVA, negative testing |
| REQ-05 | test_admin_creates_offering, test_duplicate_offering_rejected, test_offering_semester_format_rejected (5 values), test_offering_requires_course_and_teacher, test_delete_offering_without_enrollments, test_cannot_delete_offering_with_enrollments, test_cannot_delete_assigned_teacher, test_delete_unassigned_teacher, test_admin_adds_teacher_who_can_log_in, test_add_teacher_validation (5 cases), test_admin_edits_teacher_keeps_password, test_admin_changes_teacher_password, test_edit_teacher_to_existing_email_rejected, test_edit_teacher_url_rejects_non_teacher | EP, BVA, negative testing, use-case testing |
| REQ-06 | test_admin_enrolls_students, test_enroll_with_no_students_selected, test_enrolling_twice_creates_no_duplicate, test_admin_removes_student, test_cannot_enroll_after_publish, test_cannot_remove_student_after_publish | State-based testing, negative testing |
| REQ-07 | test_teacher_cannot_open_other_teachers_course | Security / access testing |
| REQ-08 | test_valid_marks_saved_and_graded | System test |
| REQ-09 | test_validate_component_accepts_limits / _rejects, test_invalid_marks_rejected_nothing_saved | BVA, EP |
| REQ-10 | test_calculate_total, test_get_grade_boundaries (22 cut-off values) | BVA, white-box path coverage |
| REQ-11 | test_gpa_* (6 tests), test_cgpa_uses_all_semesters | Unit testing |
| REQ-12 | test_status_decision_table (R1–R4), test_student_sees_only_own_results_and_status | Decision table testing |
| REQ-13 | test_lifecycle_draft_submitted_published, test_teacher_cannot_edit_after_submit, test_cannot_publish_a_draft, test_send_back_returns_to_draft, test_cannot_send_back_a_draft, test_submit_requires_all_students | State transition testing |
| REQ-14 | test_lifecycle_… (hidden before publish), test_student_sees_only_own_results_and_status | Security testing |
| REQ-15 | test_student_transcript_shows_published_semester, test_transcript_hides_unpublished_results, test_transcript_orders_semesters_and_calculates_cgpa, test_admin_views_any_student_transcript, test_admin_transcript_unknown_student_is_404, test_student_cannot_open_admin_transcript; manual test: print the transcript from the browser | System test, security testing, use-case testing |
| REQ-16 | test_wrong_role_gets_403 (5 cases), test_pages_require_login | Security / access testing |
| REQ-17 | test_change_password_min_length, test_change_password_wrong_current_password | BVA, negative testing |
| REQ-18 | test_demo_mode_is_off_by_default, test_demo_routes_return_404_when_demo_mode_off, test_demo_switch_cannot_bypass_login_when_off, test_login_page_lists_demo_accounts, test_switch_logs_in_without_password, test_switch_between_roles_in_one_session, test_switch_unknown_account_is_404, test_switch_requires_post, test_switch_to_deleted_account_warns, test_sidebar_shows_demo_panel, test_demo_students_show_documented_status (2 cases) | Security testing, EP, system test |
| REQ-19 | test_reset_restores_demo_data, test_reset_keeps_you_logged_in_as_the_same_user, test_reset_from_login_page_works_when_logged_out | State-based testing, system test |

Every message in section 7 is checked by at least one test above. In addition, test_srs_section7_messages_exist_in_code reads section 7 of this document and fails if any message listed there is no longer produced by the code, so the SRS and the code cannot drift apart unnoticed.

## 10.0 Appendix: Running the System

Install and start the system with three commands from the project folder:

```bash
pip install -r requirements.txt
python seed.py        # creates the database with demo data
python app.py         # then open http://127.0.0.1:5000 (demo mode on)
```

`python seed.py` empties and refills the tables, so it also works while the app is running. In demo mode the same reset is available from the **Reset demo data** button in the sidebar. To run without demo mode, set `SRMS_DEMO_MODE=0` before `python app.py`.

Run the automated tests with:

```bash
pytest -v
```

| Role | Email | Password |
|---|---|---|
| Admin | admin@test.com | admin123 |
| Teacher | ayesha@test.com (CS101, SE301) | teacher123 |
| Teacher | bilal@test.com (CS201, CS301, CS302L) | teacher123 |
| Student | student1@test.com … student10@test.com | student123 |

The demo data includes boundary totals (49, 50, 84, 85 and 100), a student with an F but CGPA above 2.00 (Warning), and a student with CGPA below 2.00 (Probation).

Demo accounts offered by demo mode: System Admin; Dr. Ayesha Khan and Mr. Bilal Ahmed (teachers); Ali Raza (Good Standing), Hamza Sheikh (an F in SE301, Warning once SE301 is published) and Areeba Khan (Probation).
