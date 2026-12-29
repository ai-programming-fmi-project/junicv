from datetime import UTC, datetime

from app.contracts.cv import (
    Criterion,
    CvTexts,
    DecidedBy,
    JobText,
    ProjectReasons,
    ProjectText,
    SelectedEntry,
    SelectedProject,
    SelectedSkill,
    Selection,
    SkillOrigin,
    TextPoint,
)
from app.example.github import LIBRARY, PARCEL_API, PARCEL_MAIL, code_line
from app.tables import CvRow

SKILLS = (
    SelectedSkill(
        name="Java",
        origins=(
            SkillOrigin.form_job,
            SkillOrigin.form_project,
            SkillOrigin.form_skill,
            SkillOrigin.repository,
            SkillOrigin.review,
        ),
        reason="The job asks for it.",
        on=True,
        decided_by=DecidedBy.ai,
    ),
    SelectedSkill(
        name="PostgreSQL",
        origins=(SkillOrigin.form_project, SkillOrigin.repository, SkillOrigin.review),
        reason="The job names it.",
        on=True,
        decided_by=DecidedBy.ai,
    ),
    SelectedSkill(
        name="Linux",
        origins=(SkillOrigin.user,),
        reason="The job names it, and you confirmed it.",
        on=True,
        decided_by=DecidedBy.ai,
    ),
    SelectedSkill(
        name="Kafka",
        origins=(SkillOrigin.repository,),
        reason="The job asks for message queues.",
        on=True,
        decided_by=DecidedBy.ai,
    ),
    SelectedSkill(
        name="Spring Boot",
        origins=(SkillOrigin.form_job, SkillOrigin.form_skill, SkillOrigin.repository),
        reason="Common for services in Java.",
        on=True,
        decided_by=DecidedBy.ai,
    ),
    SelectedSkill(
        name="Spring Data JPA",
        origins=(SkillOrigin.repository,),
        reason="Connects Java with a relational database.",
        on=True,
        decided_by=DecidedBy.ai,
    ),
    SelectedSkill(
        name="JUnit",
        origins=(SkillOrigin.form_job, SkillOrigin.repository),
        reason="Automated tests are part of the daily work.",
        on=True,
        decided_by=DecidedBy.ai,
    ),
    SelectedSkill(
        name="JavaScript",
        origins=(SkillOrigin.form_project, SkillOrigin.form_skill),
        reason="A second language, used in a project.",
        on=True,
        decided_by=DecidedBy.ai,
    ),
    SelectedSkill(
        name="Node.js",
        origins=(SkillOrigin.form_project,),
        reason="Backend work with another technology.",
        on=True,
        decided_by=DecidedBy.ai,
    ),
    SelectedSkill(
        name="TypeScript",
        origins=(SkillOrigin.repository,),
        reason="Used in Parcel tracker.",
        on=True,
        decided_by=DecidedBy.ai,
    ),
    SelectedSkill(
        name="Python",
        origins=(SkillOrigin.form_skill, SkillOrigin.repository),
        reason="Main language of Weather station.",
        on=True,
        decided_by=DecidedBy.ai,
    ),
    SelectedSkill(
        name="React",
        origins=(SkillOrigin.repository,),
        reason="Used in Parcel tracker.",
        on=False,
        decided_by=DecidedBy.user,
    ),
)


def example_cv(job_id: int, project_ids: dict[str, int], repository_ids: dict[str, int]) -> CvRow:
    return CvRow(
        job_id=job_id,
        proposed_at=datetime(2026, 12, 2, 9, 10, tzinfo=UTC),
        selection=example_selection(project_ids),
        texts=example_texts(project_ids, repository_ids),
    )


def example_selection(project_ids: dict[str, int]) -> Selection:
    return Selection(
        projects=(
            SelectedProject(
                project_id=project_ids["Parcel tracker"],
                reasons=ProjectReasons(
                    needs="The only proof of message queues, and it also proves Java.",
                    own_work="63 of 138 commits in a team of three, solid depth.",
                    field="Same field: parcel delivery.",
                    decided_by_criterion=Criterion.needs,
                ),
                on=True,
                decided_by=DecidedBy.ai,
            ),
            SelectedProject(
                project_id=project_ids["Library API"],
                reasons=ProjectReasons(
                    needs="The only proof of relational databases and of automated tests.",
                    own_work="Built alone, solid depth.",
                    field="Another field: libraries.",
                    decided_by_criterion=Criterion.needs,
                ),
                on=True,
                decided_by=DecidedBy.ai,
            ),
            SelectedProject(
                project_id=project_ids["Weather station"],
                reasons=ProjectReasons(
                    needs="Proves nothing that this job asks for.",
                    own_work="Built alone, solid depth, first prize at the school fair.",
                    field="Another field: measuring the weather.",
                    decided_by_criterion=Criterion.needs,
                ),
                on=False,
                decided_by=DecidedBy.ai,
            ),
            SelectedProject(
                project_id=project_ids["Event planner"],
                reasons=ProjectReasons(
                    needs="Proves nothing that this job asks for.",
                    own_work="Known only from your CV, depth unknown.",
                    field="Another field: events.",
                    decided_by_criterion=Criterion.needs,
                ),
                on=False,
                decided_by=DecidedBy.ai,
            ),
        ),
        skills=SKILLS,
        certificates=(
            SelectedEntry(
                entry_id="certificate-1",
                reason="An exam with a score in Java, which the job asks for.",
                on=True,
                decided_by=DecidedBy.ai,
            ),
            SelectedEntry(
                entry_id="certificate-2",
                reason="Graphic design is another field.",
                on=False,
                decided_by=DecidedBy.ai,
            ),
        ),
        courses=(
            SelectedEntry(
                entry_id="course-1",
                reason="The basis for work with Java.",
                on=True,
                decided_by=DecidedBy.ai,
            ),
            SelectedEntry(
                entry_id="course-2",
                reason="Useful for every backend service.",
                on=True,
                decided_by=DecidedBy.ai,
            ),
            SelectedEntry(
                entry_id="course-3",
                reason="Not relevant for this job.",
                on=False,
                decided_by=DecidedBy.ai,
            ),
        ),
        jobs=(SelectedEntry(entry_id="job-1", on=True, decided_by=DecidedBy.program),),
        education=(
            SelectedEntry(entry_id="education-1", on=True, decided_by=DecidedBy.program),
        ),
    )


def example_texts(project_ids: dict[str, int], repository_ids: dict[str, int]) -> CvTexts:
    return CvTexts(
        projects=(
            ProjectText(
                project_id=project_ids["Parcel tracker"],
                sentence="A system that follows parcels from the shop to the recipient.",
                points=(
                    TextPoint(
                        text=(
                            "Built the Java service that changes the status of a parcel "
                            "and refuses steps in the wrong order."
                        ),
                        code=code_line(
                            repository_ids,
                            "parcel-api",
                            f"{PARCEL_API}/ParcelService.java",
                            "next.ordinal() != parcel.status().ordinal() + 1",
                        ),
                    ),
                    TextPoint(
                        text=(
                            "Connected the server and the e-mail service through Kafka, "
                            "so recipients are told when a parcel arrives."
                        ),
                        code=code_line(
                            repository_ids,
                            "parcel-mail",
                            f"{PARCEL_MAIL}/ArrivalListener.java",
                            '@KafkaListener(topics = "parcel-arrived", groupId = "parcel-mail")',
                        ),
                    ),
                ),
                technologies=("Java", "Spring Boot", "Kafka"),
            ),
            ProjectText(
                project_id=project_ids["Library API"],
                sentence="A REST service that manages the books, members and loans of a library.",
                points=(
                    TextPoint(
                        text=(
                            "Designed the PostgreSQL tables so that the database itself "
                            "prevents a book from being lent twice."
                        ),
                        code=code_line(
                            repository_ids,
                            "library-api",
                            "src/main/resources/schema.sql",
                            "CREATE UNIQUE INDEX one_open_loan_per_book ON loan (book_id)",
                        ),
                    ),
                    TextPoint(
                        text="Limited every member to three open loans and tested the rule.",
                        code=code_line(
                            repository_ids,
                            "library-api",
                            f"{LIBRARY}/LoanRules.java",
                            "if (openLoans >= MAX_OPEN_LOANS) {",
                        ),
                    ),
                ),
                technologies=("Java", "Spring Boot", "PostgreSQL", "JUnit"),
            ),
        ),
        jobs=(
            JobText(
                entry_id="job-1",
                points=(
                    TextPoint(
                        text=(
                            "Fixed bugs in an invoicing service written in Java and Spring Boot "
                            "and wrote JUnit tests for the calculation of discounts."
                        )
                    ),
                    TextPoint(
                        text="Added an export of invoices as CSV files for the accounting team."
                    ),
                ),
                changed_by_user=True,
            ),
        ),
    )
