from datetime import UTC, datetime

from app.contracts.form import (
    Contacts,
    Form,
    FormCertificate,
    FormCourse,
    FormEducation,
    FormJob,
    FormLanguage,
    FormProject,
    FormSkill,
    Period,
)
from app.tables import ProfileRow

EXAMPLE_GITHUB_ID = 0

CV_TEXT = """\
Alex Example
Sofia, Bulgaria | +359 2 000 0000 | alex.example@example.com
https://example.com/example-student

WORK EXPERIENCE
Backend intern, Example Software, June 2026 - August 2026
Fixed bugs in an invoicing service written in Java and Spring Boot.
Wrote JUnit tests for the calculation of discounts.
Added an export of invoices as CSV files, used by the accounting team.

EDUCATION
BSc Computer Science, Example University, October 2024 - present
Third year.

PROJECTS
Library API, October 2025 - January 2026
A REST service for a small library: books, members and loans. Java, PostgreSQL.
Event planner, March 2025 - May 2025
A website where members of our student club sign up for events. JavaScript, Node.js.

CERTIFICATES
Java Programming Exam, Example Academy, November 2025, 86 of 100 points
Introduction to Graphic Design, Example Online School, 2023

COURSES
Object-Oriented Programming, Example University, 2025
Data Structures and Algorithms, Example University, 2026
Linear Algebra, Example University, 2025

SKILLS
Java, Spring Boot, JavaScript, Python, Git, HTML and CSS

LANGUAGES
Bulgarian (native), English (B2)
"""

FORM = Form(
    contacts=Contacts(
        name="Alex Example",
        email="alex.example@example.com",
        phone="+359 2 000 0000",
        location="Sofia, Bulgaria",
        links=("https://example.com/example-student",),
    ),
    jobs=(
        FormJob(
            id="job-1",
            quote="Backend intern, Example Software, June 2026 - August 2026",
            position="Backend intern",
            company="Example Software",
            period=Period(start="2026-06", end="2026-08"),
            description=(
                "Fixed bugs in an invoicing service written in Java and Spring Boot. "
                "Wrote JUnit tests for the calculation of discounts. "
                "Added an export of invoices as CSV files, used by the accounting team."
            ),
            technologies=("Java", "Spring Boot", "JUnit"),
        ),
    ),
    education=(
        FormEducation(
            id="education-1",
            quote="BSc Computer Science, Example University, October 2024 - present",
            school="Example University",
            degree="BSc Computer Science",
            period=Period(start="2024-10", until_now=True),
            description="Third year.",
        ),
    ),
    projects=(
        FormProject(
            id="project-1",
            quote="Library API, October 2025 - January 2026",
            name="Library API",
            description="A REST service for a small library: books, members and loans.",
            period=Period(start="2025-10", end="2026-01"),
            technologies=("Java", "PostgreSQL"),
        ),
        FormProject(
            id="project-2",
            quote="Event planner, March 2025 - May 2025",
            name="Event planner",
            description="A website where members of our student club sign up for events.",
            period=Period(start="2025-03", end="2025-05"),
            technologies=("JavaScript", "Node.js"),
        ),
    ),
    certificates=(
        FormCertificate(
            id="certificate-1",
            quote="Java Programming Exam, Example Academy, November 2025, 86 of 100 points",
            name="Java Programming Exam",
            issuer="Example Academy",
            date="2025-11",
            score="86 of 100 points",
        ),
        FormCertificate(
            id="certificate-2",
            quote="Introduction to Graphic Design, Example Online School, 2023",
            name="Introduction to Graphic Design",
            issuer="Example Online School",
            date="2023",
        ),
    ),
    courses=(
        FormCourse(
            id="course-1",
            quote="Object-Oriented Programming, Example University, 2025",
            name="Object-Oriented Programming",
            school="Example University",
            date="2025",
        ),
        FormCourse(
            id="course-2",
            quote="Data Structures and Algorithms, Example University, 2026",
            name="Data Structures and Algorithms",
            school="Example University",
            date="2026",
        ),
        FormCourse(
            id="course-3",
            quote="Linear Algebra, Example University, 2025",
            name="Linear Algebra",
            school="Example University",
            date="2025",
        ),
    ),
    skills=(
        FormSkill(id="skill-1", quote="Java", name="Java"),
        FormSkill(id="skill-2", quote="Spring Boot", name="Spring Boot"),
        FormSkill(id="skill-3", quote="JavaScript", name="JavaScript"),
        FormSkill(id="skill-4", quote="Python", name="Python"),
        FormSkill(id="skill-5", quote="Git", name="Git"),
        FormSkill(id="skill-6", quote="HTML and CSS", name="HTML and CSS"),
        FormSkill(id="skill-7", name="Docker", changed_by_user=True),
    ),
    languages=(
        FormLanguage(id="language-1", quote="Bulgarian (native)", name="Bulgarian", level="native"),
        FormLanguage(id="language-2", quote="English (B2)", name="English", level="B2"),
    ),
)


def example_profile() -> ProfileRow:
    return ProfileRow(
        github_id=EXAMPLE_GITHUB_ID,
        github_login="example-student",
        cv_text=CV_TEXT,
        cv_file_name="alex-example-cv.pdf",
        cv_page_count=1,
        cv_uploaded_at=datetime(2026, 12, 1, 10, 0, tzinfo=UTC),
        form=FORM,
        changed_at=datetime(2026, 12, 1, 10, 30, tzinfo=UTC),
    )
