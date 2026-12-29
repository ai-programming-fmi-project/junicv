from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import BigInteger, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.contracts.cv import CvTexts, Selection
from app.contracts.form import Form
from app.contracts.job import DailyTask, Requirement
from app.contracts.project import ProjectRule
from app.contracts.proof import Proof
from app.contracts.repository import RepositoryFacts, RepositorySummary
from app.contracts.review import Depth, FieldMatch, ReviewProof
from app.database import Base, ContractJson


class TaskStatus(StrEnum):
    running = "running"
    done = "done"
    failed = "failed"


class ProfileRow(Base):
    __tablename__ = "profile"

    id: Mapped[int] = mapped_column(primary_key=True)
    github_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    github_login: Mapped[str]
    last_visit_at: Mapped[datetime] = mapped_column(server_default=func.now())
    cv_text: Mapped[str | None]
    cv_file_name: Mapped[str | None]
    cv_page_count: Mapped[int | None]
    cv_uploaded_at: Mapped[datetime | None]
    form: Mapped[Form] = mapped_column(ContractJson(Form), default=Form)
    changed_at: Mapped[datetime] = mapped_column(server_default=func.now())


class ProjectRow(Base):
    __tablename__ = "project"

    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("profile.id", ondelete="CASCADE"), index=True)
    name: Mapped[str]
    sentence: Mapped[str | None]
    form_project_id: Mapped[str | None]
    suggested: Mapped[bool]
    rule: Mapped[ProjectRule]
    reason: Mapped[str]
    included: Mapped[bool | None]
    role: Mapped[str | None]
    achievement: Mapped[str | None]

    repositories: Mapped[list["RepositoryRow"]] = relationship(
        order_by="RepositoryRow.id", passive_deletes=True
    )

    @property
    def repository_ids(self) -> tuple[int, ...]:
        return tuple(repository.id for repository in self.repositories)

    @property
    def ticked(self) -> bool:
        return self.suggested if self.included is None else self.included


class RepositoryRow(Base):
    __tablename__ = "repository"
    __table_args__ = (UniqueConstraint("profile_id", "github_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("profile.id", ondelete="CASCADE"))
    project_id: Mapped[int | None] = mapped_column(
        ForeignKey("project.id", ondelete="SET NULL"), index=True
    )
    github_id: Mapped[int] = mapped_column(BigInteger)
    owner: Mapped[str]
    name: Mapped[str]
    private: Mapped[bool]
    last_commit: Mapped[str | None]
    facts: Mapped[RepositoryFacts] = mapped_column(ContractJson(RepositoryFacts))
    summary: Mapped[RepositorySummary | None] = mapped_column(ContractJson(RepositorySummary))


class RepoFileRow(Base):
    __tablename__ = "repo_file"
    __table_args__ = (UniqueConstraint("repository_id", "commit", "path"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    repository_id: Mapped[int] = mapped_column(ForeignKey("repository.id", ondelete="CASCADE"))
    commit: Mapped[str]
    path: Mapped[str]
    text: Mapped[str]


class JobRow(Base):
    __tablename__ = "job"

    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("profile.id", ondelete="CASCADE"), index=True)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    posting: Mapped[str]
    position: Mapped[str | None]
    company: Mapped[str | None]
    company_field: Mapped[str | None]
    cv_language: Mapped[str | None]
    technologies: Mapped[tuple[str, ...]] = mapped_column(
        ContractJson(tuple[str, ...]), default=()
    )
    requirements: Mapped[tuple[Requirement, ...]] = mapped_column(
        ContractJson(tuple[Requirement, ...]), default=()
    )
    daily_tasks: Mapped[tuple[DailyTask, ...]] = mapped_column(
        ContractJson(tuple[DailyTask, ...]), default=()
    )
    proof: Mapped[tuple[Proof, ...]] = mapped_column(ContractJson(tuple[Proof, ...]), default=())


class ProjectReviewRow(Base):
    __tablename__ = "project_review"
    __table_args__ = (UniqueConstraint("job_id", "project_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("job.id", ondelete="CASCADE"))
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"), index=True)
    depth: Mapped[Depth]
    field: Mapped[FieldMatch]
    proof: Mapped[tuple[ReviewProof, ...]] = mapped_column(
        ContractJson(tuple[ReviewProof, ...]), default=()
    )


class CvRow(Base):
    __tablename__ = "cv"

    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("job.id", ondelete="CASCADE"), unique=True)
    proposed_at: Mapped[datetime | None]
    selection: Mapped[Selection] = mapped_column(ContractJson(Selection), default=Selection)
    texts: Mapped[CvTexts] = mapped_column(ContractJson(CvTexts), default=CvTexts)


class AiTaskRow(Base):
    __tablename__ = "ai_task"

    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("profile.id", ondelete="CASCADE"), index=True)
    job_id: Mapped[int | None] = mapped_column(ForeignKey("job.id", ondelete="SET NULL"))
    project_id: Mapped[int | None] = mapped_column(ForeignKey("project.id", ondelete="SET NULL"))
    repository_id: Mapped[int | None] = mapped_column(
        ForeignKey("repository.id", ondelete="SET NULL")
    )
    step: Mapped[str]
    status: Mapped[TaskStatus]
    model: Mapped[str | None]
    tool_calls: Mapped[int] = mapped_column(default=0)
    input_tokens: Mapped[int | None]
    output_tokens: Mapped[int | None]
    cost_usd: Mapped[Decimal | None]
    error: Mapped[str | None]
    started_at: Mapped[datetime] = mapped_column(server_default=func.now())
    finished_at: Mapped[datetime | None]
