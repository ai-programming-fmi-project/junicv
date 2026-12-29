from datetime import UTC, datetime
from decimal import Decimal

from app.contracts.job import DailyTask, Requirement, Weight
from app.contracts.proof import (
    Answer,
    CodeSource,
    FormSource,
    Proof,
    ProofSource,
    UserSource,
    best_answer,
)
from app.contracts.review import Depth, FieldMatch, ReviewProof
from app.example.github import LIBRARY, LIBRARY_TEST, PARCEL_API, code_line
from app.tables import AiTaskRow, JobRow, ProjectReviewRow, TaskStatus

POSTING = """\
Junior Backend Developer (Java)
Example Deliveries, Sofia

We deliver parcels for small online shops. Our software plans the routes
and tells people where their parcel is.

What you will do
- Build and maintain the services behind our parcel tracking
- Write automated tests for the services you change

What we ask for
- 1 year of experience with Java
- Good knowledge of relational databases, we use PostgreSQL
- Message queues, because our services talk to each other
- You are studying computer science or a similar subject

Nice to have
- Experience with GraphQL
- You feel at home on a Linux server
- First contact with Kubernetes

What we offer
- Flexible hours during your exams
- A mentor for your first six months
"""

REQUIREMENTS = (
    Requirement(
        id="requirement-1",
        text="Java",
        weight=Weight.must,
        years=1,
        quote="1 year of experience with Java",
    ),
    Requirement(
        id="requirement-2",
        text="Relational databases",
        weight=Weight.must,
        quote="Good knowledge of relational databases, we use PostgreSQL",
    ),
    Requirement(
        id="requirement-3",
        text="Message queues",
        weight=Weight.must,
        quote="Message queues, because our services talk to each other",
    ),
    Requirement(
        id="requirement-4",
        text="A degree in progress in computer science or a similar subject",
        weight=Weight.must,
        profile_only=True,
        quote="You are studying computer science or a similar subject",
    ),
    Requirement(
        id="requirement-5",
        text="GraphQL",
        weight=Weight.nice,
        quote="Experience with GraphQL",
    ),
    Requirement(
        id="requirement-6",
        text="Linux",
        weight=Weight.nice,
        quote="You feel at home on a Linux server",
    ),
    Requirement(
        id="requirement-7",
        text="Kubernetes",
        weight=Weight.nice,
        quote="First contact with Kubernetes",
    ),
)

DAILY_TASKS = (
    DailyTask(
        id="daily-task-1",
        text="Writing automated tests",
        quote="Write automated tests for the services you change",
    ),
)

PROFILE_SOURCES = {
    "requirement-1": FormSource(
        answer=Answer.proven,
        what="Fixed bugs in a service written in Java during the internship",
        entry_id="job-1",
    ),
    "requirement-4": FormSource(
        answer=Answer.proven,
        what="Studies computer science since October 2024",
        entry_id="education-1",
    ),
    "requirement-6": UserSource(what="I look after the server of our student club"),
}

NOTES = {"requirement-1": "1 year asked, your jobs show 3 months"}


def example_job(profile_id: int, repository_ids: dict[str, int]) -> JobRow:
    return JobRow(
        profile_id=profile_id,
        created_at=datetime(2026, 12, 2, 9, 0, tzinfo=UTC),
        posting=POSTING,
        position="Junior Backend Developer",
        company="Example Deliveries",
        company_field="parcel delivery",
        technologies=("Java", "PostgreSQL", "GraphQL", "Linux", "Kubernetes"),
        requirements=REQUIREMENTS,
        daily_tasks=DAILY_TASKS,
        proof=tuple(join_proof(requirement.id, repository_ids) for requirement in REQUIREMENTS),
    )


def join_proof(requirement_id: str, repository_ids: dict[str, int]) -> Proof:
    sources: list[ProofSource] = []
    if requirement_id in PROFILE_SOURCES:
        sources.append(PROFILE_SOURCES[requirement_id])
    for review_proof in (parcel_tracker_proof(repository_ids), library_api_proof(repository_ids)):
        sources.extend(item.source for item in review_proof if item.need_id == requirement_id)

    return Proof(
        requirement_id=requirement_id,
        answer=best_answer(tuple(sources)),
        sources=tuple(sources),
        note=NOTES.get(requirement_id),
    )


def parcel_tracker_proof(repository_ids: dict[str, int]) -> tuple[ReviewProof, ...]:
    return (
        ReviewProof(
            need_id="requirement-1",
            source=CodeSource(
                answer=Answer.proven,
                what="A Java service that lets a parcel change its status only step by step",
                code=code_line(
                    repository_ids,
                    "parcel-api",
                    f"{PARCEL_API}/ParcelService.java",
                    "if (parcel == null || next.ordinal() != parcel.status().ordinal() + 1) {",
                ),
            ),
        ),
        ReviewProof(
            need_id="requirement-3",
            source=CodeSource(
                answer=Answer.proven,
                what="Sends an event when a parcel arrives",
                code=code_line(
                    repository_ids,
                    "parcel-api",
                    f"{PARCEL_API}/ParcelEvents.java",
                    "kafka.send(ARRIVED, parcel.id(), parcel.recipientEmail());",
                ),
            ),
        ),
    )


def library_api_proof(repository_ids: dict[str, int]) -> tuple[ReviewProof, ...]:
    return (
        ReviewProof(
            need_id="requirement-1",
            source=CodeSource(
                answer=Answer.proven,
                what="The rules for lending a book, written in Java",
                code=code_line(
                    repository_ids,
                    "library-api",
                    f"{LIBRARY}/LoanRules.java",
                    "static void check(int openLoans, boolean bookIsLent) {",
                ),
            ),
        ),
        ReviewProof(
            need_id="requirement-2",
            source=CodeSource(
                answer=Answer.proven,
                what="PostgreSQL tables that refer to each other",
                code=code_line(
                    repository_ids,
                    "library-api",
                    "src/main/resources/schema.sql",
                    "book_id BIGINT NOT NULL REFERENCES book (id),",
                ),
            ),
        ),
        ReviewProof(
            need_id="requirement-5",
            source=CodeSource(
                answer=Answer.similar,
                what="A REST API, another way to offer data to other programs",
                code=code_line(
                    repository_ids,
                    "library-api",
                    f"{LIBRARY}/LoanController.java",
                    '@GetMapping("/members/{memberId}/loans")',
                ),
            ),
        ),
        ReviewProof(
            need_id="daily-task-1",
            source=CodeSource(
                answer=Answer.proven,
                what="JUnit tests for the rules of lending",
                code=code_line(
                    repository_ids,
                    "library-api",
                    f"{LIBRARY_TEST}/LoanRulesTest.java",
                    "void lentBookCannotBeLentAgain() {",
                ),
            ),
        ),
    )


def example_reviews(
    job_id: int, project_ids: dict[str, int], repository_ids: dict[str, int]
) -> list[ProjectReviewRow]:
    return [
        ProjectReviewRow(
            job_id=job_id,
            project_id=project_ids["Parcel tracker"],
            depth=Depth.solid,
            field=FieldMatch.same,
            proof=parcel_tracker_proof(repository_ids),
        ),
        ProjectReviewRow(
            job_id=job_id,
            project_id=project_ids["Library API"],
            depth=Depth.solid,
            field=FieldMatch.different,
            proof=library_api_proof(repository_ids),
        ),
        ProjectReviewRow(
            job_id=job_id,
            project_id=project_ids["Weather station"],
            depth=Depth.solid,
            field=FieldMatch.different,
        ),
    ]


def example_ai_tasks(profile_id: int, job_id: int, project_ids: dict[str, int]) -> list[AiTaskRow]:
    return [
        AiTaskRow(
            profile_id=profile_id,
            job_id=job_id,
            step="read_posting",
            status=TaskStatus.done,
            model="example",
            input_tokens=1240,
            output_tokens=610,
            cost_usd=Decimal("0.0043"),
            started_at=datetime(2026, 12, 2, 9, 0, 5, tzinfo=UTC),
            finished_at=datetime(2026, 12, 2, 9, 0, 12, tzinfo=UTC),
        ),
        AiTaskRow(
            profile_id=profile_id,
            job_id=job_id,
            project_id=project_ids["Weather station"],
            step="review_project",
            status=TaskStatus.failed,
            model="example",
            tool_calls=3,
            error="No answer after 60 seconds.",
            started_at=datetime(2026, 12, 2, 9, 1, 0, tzinfo=UTC),
            finished_at=datetime(2026, 12, 2, 9, 2, 0, tzinfo=UTC),
        ),
    ]
