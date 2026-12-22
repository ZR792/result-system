# Presentation Content: Student Result Management System (SRMS)

The finished slides are in [SRMS_Presentation.pptx](SRMS_Presentation.pptx), built from this content by `tools/pptx`.

Content for a group presentation in the Software Verification and Validation course: 15 slides (title, table of contents, 4 slides per member, thank you). Each slide has the text to put on it, a picture idea and short speaker notes.

| Slides | Presenter | Topic |
|---|---|---|
| 1–2 | Member 1 | Title, table of contents |
| 3–6 | Member 1 | The project |
| 7–10 | Member 2 | How we tested it (SVV) |
| 11–14 | Member 3 | Results and conclusion |
| 15 | All | Thank you |

---

### Slide 1: Title

**On the slide:**
- Student Result Management System (SRMS)
- Software Verification and Validation
- BS Software Engineering, Sindh Madressatul Islam University
- Group members: ______, ______, ______
- Submitted to: ______

**Picture:** university logo and a screenshot of the login page.

---

### Slide 2: Table of Contents

**On the slide:**
1. Introduction and objectives
2. Users and features
3. Grading rules
4. Tech stack
5. Verification and validation approach
6. Black-box testing
7. Decision tables and state transitions
8. White-box testing
9. Test results
10. Security and performance
11. Defects found
12. Conclusion and demo

---

## Member 1: The Project

### Slide 3: Introduction and Objectives

**On the slide:**

*What is SRMS?*
- A web application for managing student results in a university department.
- Teachers enter marks; the system calculates grades, GPA and CGPA; the admin publishes results; students view them.

*Objectives*
- Calculate results automatically and correctly.
- Give each user access only to their own pages and data.
- Lock results once they are submitted and published.
- Verify and validate the system completely against its requirements.

**Speaker notes:** The project has two parts: building the system, and testing it properly. Every result has an exact correct answer, which makes the system well suited to the testing techniques of this course.

---

### Slide 4: Users and Features

**On the slide:**

| Admin | Teacher | Student |
|---|---|---|
| Manage students, teachers and courses | Enter marks for own courses | View own results |
| Enroll students in courses | See total and grade while typing | See GPA, CGPA and status |
| Review and publish results | Save or submit results | Print transcript |

- Light and dark theme.
- Demo mode: switch between users with one click during a presentation.

**Picture:** screenshots of the three dashboards.

---

### Slide 5: Grading Rules

**On the slide:**
- **Marks:** Quiz 10, Assignment 10, Midterm 30, Final 50 = Total 100
- **Grade:** A (85–100) down to F (below 50)
- **GPA / CGPA:** grade points weighted by credit hours
- **Academic status:** Good Standing, Warning (failed a course) or Probation (CGPA below 2.00)
- **Result flow:** Draft → Submitted → Published

**Picture:** the grade scale as a coloured bar from 0 to 100, and the three result stages as arrows.

**Speaker notes:** These rules are where most testing effort went, because each one has an exact expected result.

---

### Slide 6: Tech Stack

**On the slide:**

| Part | Technology |
|---|---|
| Language | Python |
| Web framework | Flask |
| Database | SQLite |
| User interface | HTML templates with Bootstrap |
| Testing | PyTest |
| Version control | Git and GitHub |

- The grading rules are kept separate from the web pages, so they can be tested on their own.

**Picture:** a simple diagram: Browser → Flask application → Database.

**Speaker notes:** Hand over to Member 2.

---

## Member 2: How We Tested It

### Slide 7: Verification and Validation Approach

**On the slide:**
- **Verification:** are we building the product right? (checked against the requirements)
- **Validation:** are we building the right product? (checked against what users need)
- The **requirements specification (SRS)** was the basis for all testing.

*Testing levels*
- Unit testing: the grading rules
- Integration and system testing: pages, database and complete user flows
- Security testing: each user can reach only their own pages
- Review: requirements document checked against the system

---

### Slide 8: Black-Box Testing

**On the slide:**

*Equivalence partitioning:* divide inputs into valid and invalid groups and test one value from each.
- Example: midterm mark: valid 0–30; invalid: negative, above 30, text, empty.

*Boundary value analysis:* test exactly at the limits and just outside them.
- Example: total 49 → F, 50 → D; 84 → A-, 85 → A.
- Example: midterm 30 accepted, 31 rejected.

**Picture:** a number line from 0 to 100 with the grade limits marked.

**Speaker notes:** Most errors happen at boundaries, so every grade limit was tested.

---

### Slide 9: Decision Tables and State Transitions

**On the slide:**

*Decision table: academic status*

| CGPA 2.00 or more? | Failed a course? | Status |
|---|---|---|
| Yes | No | Good Standing |
| Yes | Yes | Warning |
| No | Any | Probation |

*State transition: result flow*
- Draft → Submitted → Published
- Tested that results cannot be edited once submitted and cannot be published before they are submitted.

**Picture:** the result flow state diagram (`tools/md2docx/diagrams/br07-states.png`).

---

### Slide 10: White-Box Testing

**On the slide:**
- Looked inside the code and drew **control flow graphs** of the grading functions.
- Calculated **cyclomatic complexity** to know how many paths to test.
  - Grade calculation: 5
  - GPA calculation: 4
- Every possible path was tested.
- Found one line of code that can never run (unreachable code).

**Picture:** the control flow graph (`tools/md2docx/diagrams/cfg-get-grade.png`).

**Speaker notes:** Cyclomatic complexity = number of decisions + 1. Hand over to Member 3.

---

## Member 3: Results and Conclusion

### Slide 11: Test Results

**On the slide:**
- **167 automated tests, all passed (100%)**
- 110 documented test cases, plus 10 manual test cases
- Every requirement has at least one passing test
- A traceability matrix links each requirement to its tests

**Picture:** screenshot of the terminal showing `167 passed`.

---

### Slide 12: Security and Performance

**On the slide:**

*Security*
- Pages need login.
- Wrong user type gets "Access denied".
- Teachers see only their own courses; students see only their own results.

*Performance*
- Every page loads well under the 2-second target (most in under 0.1 seconds).

*Data safety*
- If any mark is invalid, nothing is saved.

---

### Slide 13: Defects Found

**On the slide:**
- **12 defects found** in the code, the requirements document and the tests.
- Examples:
  - Missing protection against cross-site request forgery (a security weakness)
  - Semesters shown in the wrong order on one page
  - A line of code that can never run
  - Missing and incorrect items in the requirements document
- 7 are fixed; the rest are recorded with suggested fixes.

**Speaker notes:** Even with all tests passing, testing from different angles still found problems. Passing tests do not prove a system has no bugs.

---

### Slide 14: Conclusion and Demo

**On the slide:**

*Conclusion*
- A working result management system for three types of users.
- Tested with black-box, white-box, security and review techniques.
- All requirements met; open defects are documented.

*What we learned*
- Planning for testing early makes testing easier.
- Different techniques find different problems.
- Passing tests do not prove there are no bugs.

*Live demo*

**Speaker notes:** Start the app beforehand (`python app.py`, open http://127.0.0.1:5000) and use the demo panel to switch users:
1. Teacher: enter an invalid mark (31) and see it rejected; complete the marks and submit.
2. Admin: publish the results.
3. Student: see the grade, GPA and status.
4. As a student, open an admin page and see "Access denied".
5. Run `pytest` and show all tests passing.

---

### Slide 15: Thank You

**On the slide:**
- Thank you
- Questions?

---

## Possible Questions

| Question | Short answer |
|---|---|
| What is the difference between verification and validation? | Verification checks the system against its requirements; validation checks it meets users' needs. |
| What is boundary value analysis? | Testing at the limits of a range and just outside them, e.g. 49 and 50 for the pass mark. |
| What is cyclomatic complexity? | The number of independent paths through the code: decisions + 1. |
| If all tests pass, why are there defects? | Tests only check what they were designed for; other techniques found the remaining problems. |
| Can a student see another student's results? | No, each student sees only their own published results. |
