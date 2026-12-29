# T03 Contracts and example data

| | |
|---|---|
| **Issue** | https://github.com/ai-programming-fmi-project/junicv/issues/4 |
| **Branch** | `t03-contracts-and-example-data` |
| **Steps** | "What is saved" and the outputs of all steps |
| **Needs** | T02 |
| **Author** | Kristiyan Bogdanov |
| **Status** | implemented |

## 1. Goal

One set of Pydantic models describes everything that is saved between the steps. The 8 tables use these models, and the TypeScript types are generated from them. An invented profile with a finished CV can be loaded, so one person can build a screen while the other builds the AI step that fills it.

## 2. Starting point

| Path | What it is | Use, extend or do not change |
|---|---|---|
| `backend/app/main.py` | FastAPI app with `GET /api/health` | Do not change |
| `backend/tests/test_health.py` | Test of the health check, works without a database | Do not change |
| `backend/requirements.txt` | Python dependencies with fixed versions | Extend |
| `frontend/package.json`, `frontend/package-lock.json` | Frontend dependencies and scripts | Extend |
| `docker-compose.yml` | Services `db` (`postgres:18.7`), `backend`, `frontend` | Do not change. It already passes `DATABASE_URL` to the backend |
| `.github/workflows/tests.yml` | Backend tests and frontend build on every pull request | Extend |
| `README.md`, `CLAUDE.md` | Start and commands | Extend, only as phase 5 says |
| `docs/process.md` | "What is saved" was completed together with this spec | Do not change |

There is no database code yet.

**Needed to run it:** Docker. `DATABASE_URL` may stay empty in `.env`; Compose then uses its own database. No keys.

**New dependencies**

| Package | Version | Reason |
|---|---|---|
| `pydantic` | 2.14.4 | Already installed through FastAPI. Now we import it ourselves, so its version is fixed |
| `sqlalchemy` | 2.1.10 | Tables as Python classes, links and changes without handwritten SQL |
| `psycopg[binary]` | 3.3.11 | PostgreSQL driver for SQLAlchemy, known from weeks 6 to 8 of the course |
| `json-schema-to-typescript` (dev) | 17.0.2 | Generates the TypeScript types. `openapi-typescript` needs TypeScript 5, and we have 7.1.2 |

## 3. Scope

**Included:**

- Contracts in `backend/app/contracts/`
- The 8 tables, and one command that creates them
- One invented profile, and one command that loads it
- Generated types in `frontend/src/contracts.ts`, and a check in CI that they are up to date
- The setup of a separate test database for the tests of the next tickets, also in CI

**Not included:**

| What | Where it belongs |
|---|---|
| API endpoints for this data | The ticket of each screen |
| Output schemas of the AI steps | The ticket of each AI step. It converts its answer into these contracts |
| Checks that need other data, such as "the quote stands in the CV" or "1 to 3 projects are chosen" | The ticket of the step. Here only the example is checked |
| Suggestions in the form | T19 adds a column to `profile` |
| The question "Is A part of B?" | T18 |
| Photo | T29 adds a column to `profile` |
| GitHub access token and session | T07 |
| Two versions of a text side by side | T26 |

## 4. Contracts

Everything in this section is new. The code was tried out with the versions above. Use it as it is.

### 4.1 Overview

| File in `backend/app/` | Content |
|---|---|
| `contracts/base.py` | `Contract`, the base of all contracts, and `new_id` |
| `contracts/form.py` | `Form` and its entries |
| `contracts/profile.py` | `Profile` |
| `contracts/repository.py` | `Repository`, `RepositoryFacts` (step 4), `RepositorySummary` (step 5) |
| `contracts/project.py` | `Project` (steps 5 to 7) |
| `contracts/proof.py` | `Proof` and its three kinds of source |
| `contracts/job.py` | `Job`, `Requirement`, `DailyTask` (steps 9 to 12) |
| `contracts/review.py` | `ProjectReview` (step 11b) |
| `contracts/cv.py` | `Cv`, `Selection` (steps 13 and 14), `CvTexts` (steps 15 to 18) |
| `contracts/__init__.py` | `SHARED_CONTRACTS`, the contracts that the frontend gets |
| `contracts/export.py` | Prints the JSON Schema for the generator |
| `database.py` | Connection, `Base`, `ContractJson`, `get_session` |
| `tables.py` | The 8 tables |
| `reset_database.py` | Command: delete everything, create the tables, load the example |
| `load_example.py` | Command: load only the example |
| `example/` | The invented data |

Names: a table class ends with `Row` (`ProjectRow`), the contract has the plain name (`Project`). A contract is made from a row with `Project.model_validate(row)`.

**How the parts refer to each other**

| Reference | Points to |
|---|---|
| `entry_id`, `form_project_id` | `id` of an entry in the form |
| `requirement_id` | `id` of a requirement of the same job |
| `need_id` | `id` of a requirement or a daily task of the same job |
| `project_id`, `repository_id`, `job_id` | Primary key of the table |

The CV refers to the form and does not copy it. Contacts and languages are always printed from the form, so they are not in `Selection`. The order of a list is the order in the CV.

### 4.2 Code of the contracts

`backend/app/contracts/base.py`

```python
from uuid import uuid4

from pydantic import BaseModel, ConfigDict


class Contract(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        from_attributes=True,
        json_schema_serialization_defaults_required=True,
    )


def new_id(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex[:8]}"
```

`backend/app/contracts/form.py`

```python
from typing import Annotated, Self

from pydantic import Field, StringConstraints, model_validator

from app.contracts.base import Contract

PartialDate = Annotated[str, StringConstraints(pattern=r"^\d{4}(-(0[1-9]|1[0-2]))?$")]


class Period(Contract):
    start: PartialDate | None = None
    end: PartialDate | None = None
    until_now: bool = False

    @model_validator(mode="after")
    def check_order(self) -> Self:
        if self.until_now and self.end:
            raise ValueError("a period until now has no end")
        if self.start and self.end:
            length = min(len(self.start), len(self.end))
            if self.start[:length] > self.end[:length]:
                raise ValueError("the start is after the end")
        return self


class Contacts(Contract):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    links: tuple[str, ...] = ()
    changed_by_user: bool = False


class FormEntry(Contract):
    id: Annotated[str, Field(min_length=1)]
    quote: str | None = None
    changed_by_user: bool = False

    @model_validator(mode="after")
    def check_origin(self) -> Self:
        if not self.quote and not self.changed_by_user:
            raise ValueError("an entry needs a quote from the CV or the mark changed_by_user")
        return self


class FormJob(FormEntry):
    position: str
    company: str
    period: Period = Period()
    description: str | None = None
    technologies: tuple[str, ...] = ()


class FormEducation(FormEntry):
    school: str
    degree: str | None = None
    period: Period = Period()
    description: str | None = None


class FormProject(FormEntry):
    name: str
    description: str | None = None
    period: Period = Period()
    technologies: tuple[str, ...] = ()
    achievement: str | None = None


class FormCertificate(FormEntry):
    name: str
    issuer: str | None = None
    date: PartialDate | None = None
    score: str | None = None


class FormCourse(FormEntry):
    name: str
    school: str | None = None
    date: PartialDate | None = None


class FormSkill(FormEntry):
    name: str


class FormLanguage(FormEntry):
    name: str
    level: str | None = None


class Form(Contract):
    contacts: Contacts = Contacts()
    jobs: tuple[FormJob, ...] = ()
    education: tuple[FormEducation, ...] = ()
    projects: tuple[FormProject, ...] = ()
    certificates: tuple[FormCertificate, ...] = ()
    courses: tuple[FormCourse, ...] = ()
    skills: tuple[FormSkill, ...] = ()
    languages: tuple[FormLanguage, ...] = ()

    @property
    def entries(self) -> tuple[FormEntry, ...]:
        return (
            *self.jobs,
            *self.education,
            *self.projects,
            *self.certificates,
            *self.courses,
            *self.skills,
            *self.languages,
        )

    @model_validator(mode="after")
    def check_ids(self) -> Self:
        ids = [entry.id for entry in self.entries]
        if len(ids) != len(set(ids)):
            raise ValueError("two form entries have the same id")
        return self
```

`backend/app/contracts/profile.py`

```python
from datetime import datetime

from app.contracts.base import Contract
from app.contracts.form import Form


class Profile(Contract):
    id: int
    github_login: str
    cv_file_name: str | None
    cv_page_count: int | None
    cv_uploaded_at: datetime | None
    form: Form
    changed_at: datetime
```

`backend/app/contracts/repository.py`

```python
from datetime import datetime
from enum import StrEnum
from typing import Self

from pydantic import model_validator

from app.contracts.base import Contract


class RepositoryType(StrEnum):
    product = "product"
    exercises = "exercises"
    materials = "materials"
    settings = "settings"
    no_code = "no_code"
    unclear = "unclear"


class Language(Contract):
    name: str
    bytes: int


class FileInfo(Contract):
    path: str
    size: int


class DependencyFile(Contract):
    path: str
    text: str


class Contributor(Contract):
    login: str | None
    commits: int


class RepositoryFacts(Contract):
    url: str
    default_branch: str
    read_branch: str
    description: str | None = None
    topics: tuple[str, ...] = ()
    readme: str | None = None
    demo_url: str | None = None
    fork_of: str | None = None
    archived: bool = False
    first_commit_at: datetime | None = None
    last_commit_at: datetime | None = None
    languages: tuple[Language, ...] = ()
    dependency_files: tuple[DependencyFile, ...] = ()
    files: tuple[FileInfo, ...] = ()
    contributors: tuple[Contributor, ...] = ()
    own_files: tuple[str, ...] | None = None


class Technology(Contract):
    name: str
    found_in: str


class RepositorySummary(Contract):
    type: RepositoryType
    quote: str | None = None
    sentence: str
    technologies: tuple[Technology, ...] = ()
    achievement: str | None = None

    @model_validator(mode="after")
    def check_quote(self) -> Self:
        if self.type != RepositoryType.unclear and not self.quote:
            raise ValueError("a type other than unclear needs a quote")
        return self


class Repository(Contract):
    id: int
    project_id: int | None
    owner: str
    name: str
    private: bool
    last_commit: str | None
    facts: RepositoryFacts
    summary: RepositorySummary | None
```

`backend/app/contracts/project.py`

```python
from enum import StrEnum

from app.contracts.base import Contract


class ProjectRule(StrEnum):
    only_in_cv = "only_in_cv"
    no_own_commits = "no_own_commits"
    no_product = "no_product"
    anything_else = "anything_else"


class Project(Contract):
    id: int
    name: str
    sentence: str | None
    form_project_id: str | None
    repository_ids: tuple[int, ...]
    suggested: bool
    rule: ProjectRule
    reason: str
    included: bool | None
    ticked: bool
    role: str | None
    achievement: str | None
```

`backend/app/contracts/proof.py`

```python
from enum import StrEnum
from typing import Annotated, Literal, Self

from pydantic import Field, model_validator

from app.contracts.base import Contract


class Answer(StrEnum):
    proven = "proven"
    similar = "similar"
    not_found = "not_found"


FoundAnswer = Literal[Answer.proven, Answer.similar]


class CodeLine(Contract):
    repository_id: int
    path: str
    line: Annotated[int, Field(ge=1)]
    quote: Annotated[str, Field(min_length=1)]


class FormSource(Contract):
    kind: Literal["form"] = "form"
    answer: FoundAnswer
    what: str
    entry_id: str


class CodeSource(Contract):
    kind: Literal["code"] = "code"
    answer: FoundAnswer
    what: str
    code: CodeLine


class UserSource(Contract):
    kind: Literal["user"] = "user"
    answer: Literal[Answer.proven] = Answer.proven
    what: str


ProofSource = Annotated[FormSource | CodeSource | UserSource, Field(discriminator="kind")]


class Proof(Contract):
    requirement_id: str
    answer: Answer
    sources: tuple[ProofSource, ...] = ()
    note: str | None = None

    @model_validator(mode="after")
    def check_answer(self) -> Self:
        if self.answer != best_answer(self.sources):
            raise ValueError("the answer is not the best answer of the sources")
        return self


def best_answer(sources: tuple[ProofSource, ...]) -> Answer:
    answers = {source.answer for source in sources}
    for answer in (Answer.proven, Answer.similar):
        if answer in answers:
            return answer
    return Answer.not_found
```

`backend/app/contracts/job.py`

```python
from datetime import datetime
from enum import StrEnum
from typing import Annotated

from pydantic import Field

from app.contracts.base import Contract
from app.contracts.proof import Proof


class Weight(StrEnum):
    must = "must"
    nice = "nice"


class Requirement(Contract):
    id: Annotated[str, Field(min_length=1)]
    text: str
    weight: Weight
    profile_only: bool = False
    years: Annotated[int, Field(ge=1)] | None = None
    quote: Annotated[str, Field(min_length=1)]


class DailyTask(Contract):
    id: Annotated[str, Field(min_length=1)]
    text: str
    quote: Annotated[str, Field(min_length=1)]


class Job(Contract):
    id: int
    created_at: datetime
    posting: str
    position: str | None
    company: str | None
    company_field: str | None
    cv_language: str | None
    technologies: tuple[str, ...]
    requirements: tuple[Requirement, ...]
    daily_tasks: tuple[DailyTask, ...]
    proof: tuple[Proof, ...]
```

`backend/app/contracts/review.py`

```python
from enum import StrEnum

from app.contracts.base import Contract
from app.contracts.proof import CodeSource


class Depth(StrEnum):
    small = "small"
    solid = "solid"
    deep = "deep"


class FieldMatch(StrEnum):
    same = "same"
    related = "related"
    different = "different"


class ReviewProof(Contract):
    need_id: str
    source: CodeSource


class ProjectReview(Contract):
    id: int
    job_id: int
    project_id: int
    depth: Depth
    field: FieldMatch
    proof: tuple[ReviewProof, ...]
```

`backend/app/contracts/cv.py`

```python
from datetime import datetime
from enum import StrEnum
from typing import Self

from pydantic import model_validator

from app.contracts.base import Contract
from app.contracts.proof import CodeLine


class DecidedBy(StrEnum):
    program = "program"
    ai = "ai"
    user = "user"


class Criterion(StrEnum):
    needs = "needs"
    own_work = "own_work"
    field = "field"


class SkillOrigin(StrEnum):
    form_job = "form_job"
    form_project = "form_project"
    form_skill = "form_skill"
    repository = "repository"
    review = "review"
    user = "user"


class SelectedItem(Contract):
    on: bool
    decided_by: DecidedBy


class ProjectReasons(Contract):
    needs: str
    own_work: str
    field: str
    decided_by_criterion: Criterion


class SelectedProject(SelectedItem):
    project_id: int
    reasons: ProjectReasons | None = None
    own_words: str | None = None


class SelectedSkill(SelectedItem):
    name: str
    origins: tuple[SkillOrigin, ...]
    reason: str | None = None


class SelectedEntry(SelectedItem):
    entry_id: str
    reason: str | None = None


class Selection(Contract):
    projects: tuple[SelectedProject, ...] = ()
    skills: tuple[SelectedSkill, ...] = ()
    certificates: tuple[SelectedEntry, ...] = ()
    courses: tuple[SelectedEntry, ...] = ()
    jobs: tuple[SelectedEntry, ...] = ()
    education: tuple[SelectedEntry, ...] = ()

    @model_validator(mode="after")
    def check_repeats(self) -> Self:
        check_unique("project", [item.project_id for item in self.projects])
        check_unique("skill", [item.name.casefold() for item in self.skills])
        for name in ("certificates", "courses", "jobs", "education"):
            check_unique(name, [item.entry_id for item in getattr(self, name)])
        return self


class TextPoint(Contract):
    text: str
    code: CodeLine | None = None


class ProjectText(Contract):
    project_id: int
    sentence: str
    points: tuple[TextPoint, ...]
    technologies: tuple[str, ...] = ()
    changed_by_user: bool = False


class JobText(Contract):
    entry_id: str
    points: tuple[TextPoint, ...]
    changed_by_user: bool = False


class CvTexts(Contract):
    projects: tuple[ProjectText, ...] = ()
    jobs: tuple[JobText, ...] = ()

    @model_validator(mode="after")
    def check_repeats(self) -> Self:
        check_unique("project text", [text.project_id for text in self.projects])
        check_unique("job text", [text.entry_id for text in self.jobs])
        return self


class Cv(Contract):
    id: int
    job_id: int
    proposed_at: datetime | None
    selection: Selection
    texts: CvTexts


def check_unique(what: str, values: list) -> None:
    if len(values) != len(set(values)):
        raise ValueError(f"{what}: the same item stands twice")
```

`backend/app/contracts/__init__.py`

```python
from app.contracts.cv import Cv
from app.contracts.job import Job
from app.contracts.profile import Profile
from app.contracts.project import Project
from app.contracts.repository import Repository
from app.contracts.review import ProjectReview

SHARED_CONTRACTS = (Profile, Repository, Project, Job, ProjectReview, Cv)
```

`backend/app/contracts/export.py`

```python
import json

from pydantic.json_schema import GenerateJsonSchema, models_json_schema

from app.contracts import SHARED_CONTRACTS


class SchemaWithoutFieldTitles(GenerateJsonSchema):
    def field_title_should_be_set(self, schema) -> bool:
        return False


def contracts_schema() -> dict:
    _, schema = models_json_schema(
        [(contract, "serialization") for contract in SHARED_CONTRACTS],
        schema_generator=SchemaWithoutFieldTitles,
    )
    return schema | {"title": "Contracts"}


if __name__ == "__main__":
    print(json.dumps(contracts_schema(), indent=2))
```

### 4.3 Database

`backend/app/database.py`

```python
import os
from collections.abc import Iterator
from datetime import datetime
from typing import Any

from pydantic import TypeAdapter
from sqlalchemy import DateTime, create_engine
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.types import TypeDecorator


class Base(DeclarativeBase):
    type_annotation_map = {datetime: DateTime(timezone=True)}


class ContractJson(TypeDecorator):
    impl = JSONB(none_as_null=True)
    cache_ok = True

    def __init__(self, contract: Any) -> None:
        super().__init__()
        self.contract = contract
        self._adapter = TypeAdapter(contract)

    def process_bind_param(self, value: Any, dialect: Any) -> Any:
        if value is None:
            return None
        data = self._adapter.dump_python(value, mode="json", warnings=False)
        self._adapter.validate_python(data)
        return data

    def process_result_value(self, value: Any, dialect: Any) -> Any:
        return None if value is None else self._adapter.validate_python(value)


engine = create_engine(os.environ["DATABASE_URL"])
SessionLocal = sessionmaker(engine)


def get_session() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session
```

`backend/app/tables.py`

```python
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
```

### 4.4 Commands

| Command, in the root of the repository | What it does | Last line of the output |
|---|---|---|
| `docker compose exec backend python -m app.reset_database` | Deletes **all** data, creates the 8 tables, loads the example | `Created 8 tables and loaded the example profile.` |
| `docker compose exec backend python -m app.load_example` | Replaces only the example profile | `Loaded the example profile.` |
| `docker compose exec -T backend python -m app.contracts.export \| docker compose exec -T frontend npm run contracts` | Writes `frontend/src/contracts.ts` | – |

- `reset_database.py` runs `DROP SCHEMA public CASCADE`, `CREATE SCHEMA public` and `Base.metadata.create_all` in one transaction. `drop_all` is not enough, because it does not know tables that were renamed or removed. The function is `create_tables(connection: Connection) -> None`; the setup of the test database uses it too.
- `load_example.py` has `load_example(session: Session) -> ProfileRow`. It deletes the profile with `github_id` 0, adds the new one and calls `flush`, not `commit`. The command commits.
- Script in `frontend/package.json`: `"contracts": "json2ts --unreachableDefinitions -o src/contracts.ts"`

**Example of the output**

```python
Requirement(id="requirement-1", text="Java", weight="must", years=1, quote="1 year of experience with Java")
```

```json
{"id": "requirement-1", "text": "Java", "weight": "must", "profile_only": false, "years": 1, "quote": "1 year of experience with Java"}
```

```ts
export interface Requirement {
  id: string;
  text: string;
  weight: Weight;
  profile_only: boolean;
  years: number | null;
  quote: string;
}
```

### 4.5 The example

The people, companies and code are invented. It follows "The example in this document" in `docs/process.md`, with one more project that stands only in the CV.

**Profile:** `github_id` 0, which GitHub never gives to a real account, and `github_login` `example-student`. The e-mail address ends with `@example.com`, and all addresses of repositories start with `https://example.com/`. The CV text is a short text in English that contains every quote of the form.

**Form:** 1 job (an internship of 3 months with Java), 1 education (a degree, `until_now`), 2 projects (Library API and Event planner), 2 certificates, 3 courses, at least 6 skills, 2 languages. One skill was added by the user: no quote, `changed_by_user` true.

| Project | Repositories | `rule` | `suggested` | `included` | Special |
|---|---|---|---|---|---|
| Parcel tracker | `parcel-api`, `parcel-mail`, `parcel-web` | `anything_else` | true | empty | Team of three, so `own_files` is filled in. Role filled in |
| Library API | `library-api` | `anything_else` | true | empty | Has a `form_project_id`. No achievement |
| Weather station | `weather-box` | `anything_else` | true | empty | Achievement: first prize at the school fair |
| Homework | `oop-homework` | `no_product` | false | empty | Not ticked, type `exercises` |
| Event planner | none | `only_in_cv` | true | true | Only in the CV, has a `form_project_id`. Kept by the user |

**Stored code:** for each of the 5 repositories of ticked projects a README and at least one source file, 10 to 40 lines each, for the `last_commit` of the repository. For `oop-homework` nothing.

**Job:** a junior backend developer at the invented company "Example Deliveries", field "parcel delivery". The posting contains the quote of every requirement and daily task.

| Requirement | Weight | Answer | Source |
|---|---|---|---|
| Java, 1 year | must | proven | The job, and code in Parcel tracker and Library API. Note: "1 year asked, your jobs show 3 months" |
| Relational databases | must | proven | Code in Library API |
| Message queues | must | proven | Code in `parcel-api` |
| A degree in progress, `profile_only` | must | proven | The education |
| GraphQL | nice | similar | Code in Library API: a REST API |
| Linux | nice | proven | The user: "I look after the server of our student club" |
| Kubernetes | nice | not found | None |

One daily task: writing automated tests. The review of Library API supports it.

**Project reviews**

| Project | Depth | Field | Proof |
|---|---|---|---|
| Parcel tracker | solid | same | Java, message queues |
| Library API | solid | different | Java, relational databases, GraphQL (similar), the daily task |
| Weather station | solid | different | None |

**CV**

| Part | Content |
|---|---|
| Projects | Parcel tracker and Library API are on, Weather station and Event planner are off. All decided by `ai`, with reasons |
| Skills | 10 to 16 are on, decided by `ai`. One is off, decided by `user` |
| Certificates and courses | 1 certificate and 2 courses are on, 1 certificate and 1 course are off, with reasons |
| Jobs and education | All on, decided by `program` |
| Texts | One for each project that is on, with two points and 3 to 5 technologies. One for the job. Exactly one text has `changed_by_user` true |

**AI tasks:** one that is `done`, with model `example`, tokens and cost, and one that is `failed`, with an error.

**Files:** `backend/app/example/profile.py` (CV text and form), `github.py` (repositories, projects, stored code), `job.py` (posting, requirements, proof, reviews), `cv.py` (selection and texts). Ids of the form are fixed and readable, for example `job-1`. Primary keys are given by the database, so functions that need them get them as arguments.

## 5. Rules

**Contracts**

- **R1:** A contract refuses unknown fields.
- **R2:** A contract cannot be changed after it was made. A change makes a new one with `model_copy(update=...)`, and lists are tuples. Reason: SQLAlchemy does not notice a change inside a JSON column, so it would be lost without an error.
- **R3** (step 2): A date is `YYYY` or `YYYY-MM`, with a month from 01 to 12.
- **R4** (step 2): A period does not end before it starts. If one of the dates has no month, only the years are compared. A period with `until_now` has no end.
- **R5** (steps 2 and 3): Every form entry has a quote or the mark `changed_by_user`.
- **R6:** All entries of one form have different ids, also across the lists.
- **R7:** `new_id` never gives the id of a deleted entry again, because an older CV could still refer to it. It uses a random part.
- **R8** (step 5): Every repository type except `unclear` has a quote.
- **R9** (step 11): The answer of a requirement is the best answer of its sources: Proven before Similar before Not found. Without a source it is Not found.
- **R10** (step 12): A source from the user is always Proven.
- **R11** (steps 13 and 15): No project, skill, certificate, course, job, education or text stands twice in a CV. Skills are compared without upper and lower case.

**Database**

- **R12:** Exactly the 8 tables from "What is saved" exist after `reset_database`, also when it runs twice.
- **R13:** JSON is checked by its contract when it is written and when it is read. Invalid JSON raises an error.
- **R14:** Deleting a profile deletes all its rows in the other 7 tables.
- **R15** (step 5): A repository belongs to at most one project. Deleting a project keeps its repositories.
- **R16:** One profile per GitHub account, one row per profile and repository, one row per repository, commit and path, one review per job and project, one CV per job.
- **R17** (step 7): `ticked` is `included` if the user has decided, otherwise `suggested`.

**Example**

- **R18:** Loading the example twice gives one example profile, and other profiles stay unchanged.
- **R19:** Every reference in the example points to something that exists.
- **R20:** Every quote in the example stands in its source: form quotes in the CV text, quotes of requirements and daily tasks in the posting, quotes of repository types in the name, description or README, and quotes of code in exactly this line of the stored file.
- **R21:** The example has each case from section 4.5: a team project, a project only in the CV, a project that is not ticked, a project without an achievement, all three answers and all three kinds of source.

**Types and tests**

- **R22:** `frontend/src/contracts.ts` is generated, committed and never edited by hand. CI fails if it does not match the Python contracts.
- **R23:** Tests never read or change the normal database.

## 6. AI call

Not needed. This ticket calls no model.

## 7. Screen

Not needed. This ticket changes no screen.

## 8. Errors

These errors are seen only by the team, in the terminal.

| Situation | What the program does | What the user sees |
|---|---|---|
| A contract gets an invalid value | Pydantic raises `ValidationError` | The field and the reason |
| Invalid JSON is written | SQLAlchemy raises `StatementError` with the Pydantic error, nothing is saved | The field and the reason |
| Stored JSON no longer fits a changed contract | Reading raises `ValidationError` | The field and the reason. The README says to run `reset_database` |
| The tables do not exist | PostgreSQL error `relation ... does not exist` | The README says to run `reset_database` |
| `DATABASE_URL` is missing | `KeyError: 'DATABASE_URL'` at the start | The name of the setting |
| The export fails while types are generated | `json2ts` gets no input and ends with exit code 1 | "Error parsing JSON from standard input" |

## 9. Tests

**Without a model**

This ticket needs no tests. It has data shapes, tables and two commands for developers, but no process of the user yet. The processes that use them are tested in their own tickets, for example uploading a CV in T08 and deleting all data in T30.

What is checked instead:

| Rules | Checked by |
|---|---|
| R12, R18 | The commands in the checks of phases 3 and 4. CI also runs `python -m app.reset_database` on an empty database, so it fails if tables, contracts and example do not fit together |
| R14 | T30, which deletes all data of a user |
| R17 | T10, where the user ticks projects |
| R19 to R21 | A person, see section 11 |
| R22 | The CI job `contracts` |
| R23 | The setup below always uses the test database |
| All others | The contracts and PostgreSQL refuse wrong data. The tests of later processes use them |

**Setup of the test database** for the next tickets, in `backend/tests/conftest.py`:

- A fixture for the whole run takes `DATABASE_URL`, adds `_test` to the name of the database, deletes this test database if it exists (`DROP DATABASE IF EXISTS ... WITH (FORCE)`), creates it again and calls `create_tables`. Creating a database needs a connection with `isolation_level="AUTOCOMMIT"`.
- A fixture `session` opens a connection and a transaction, gives `Session(connection, join_transaction_mode="create_savepoint")` to the test and rolls everything back afterwards. So a test may call `commit`, and no test sees the data of another.
- `test_health.py` does not use these fixtures.

**With a model:** not needed.

**Limit for the cost of all test runs:** 0, no model is called.

## 10. Phases

### Phase 1: contracts

**Result:** all contracts exist and check their rules.

**Files:** new `backend/app/contracts/*.py` without `export.py`; changed `backend/requirements.txt`

- [x] Add `pydantic`, `sqlalchemy` and `psycopg[binary]` to `requirements.txt`, then start again with `docker compose up --build`
- [x] Contracts from section 4.2

**Check:** `docker compose exec backend python -c "import app.contracts"` ends without an error.

### Phase 2: TypeScript types

**Result:** the frontend has types that match the contracts, and CI notices when they do not.

**Files:** new `backend/app/contracts/export.py`, `frontend/src/contracts.ts` (generated); changed `frontend/package.json`, `frontend/package-lock.json`, `.github/workflows/tests.yml`

- [x] `export.py` from section 4.2
- [x] Add the dev dependency without a local Node: `docker run --rm -v "$PWD/frontend":/app -w /app node:24.24.0-slim npm install --package-lock-only --save-dev --save-exact json-schema-to-typescript@17.0.2`
- [x] Add the script `contracts`, start again with `docker compose up --build`, generate the file
- [x] CI job `contracts`: Python 3.12 and Node 24 as in the other two jobs, install both, run `(cd backend && python -m app.contracts.export) | (cd frontend && npm run contracts)`, then `git diff --exit-code frontend/src/contracts.ts`. Set `shell: bash` for this step, so that an error of the first command also fails the job

**Check:**

1. Run the third command from section 4.4 twice. After the second time `git diff --stat frontend/src/contracts.ts` shows no new change.
2. `docker compose exec frontend npm run build` ends without an error.
3. Rename a field in a contract, generate, and see the change in `git diff`. Then undo it.

### Phase 3: tables

**Result:** the 8 tables can be created with one command, and a test database is ready for the next tickets.

**Files:** new `backend/app/database.py`, `backend/app/tables.py`, `backend/app/reset_database.py`, `backend/tests/conftest.py`; changed `.github/workflows/tests.yml`

- [x] Database and tables from section 4.3
- [x] `reset_database.py`, still without the example. Until phase 4 its last line is `Created 8 tables.`
- [x] Setup of the test database from section 9
- [x] CI job `backend`: service `postgres:18.7` with user, password and database `junicv`, a health check with `pg_isready`, port 5432, and `DATABASE_URL=postgresql://junicv:junicv@localhost:5432/junicv`. Run `python -m app.reset_database` before the tests

**Check:**

1. `docker compose exec backend python -m app.reset_database`, twice: both times `Created 8 tables.`
2. `docker compose exec db psql -U junicv -c '\dt'` shows `ai_task`, `cv`, `job`, `profile`, `project`, `project_review`, `repo_file`, `repository`.
3. `docker compose exec backend python -m pytest`: all tests pass.

### Phase 4: example

**Result:** one invented profile with a finished CV is in the database.

**Files:** new `backend/app/example/*.py`, `backend/app/load_example.py`; changed `backend/app/reset_database.py`

- [x] Data from section 4.5
- [x] `load_example.py`, and call it in `reset_database.py`

**Check:**

1. `docker compose exec backend python -m app.reset_database` ends with `Created 8 tables and loaded the example profile.`
2. `docker compose exec backend python -m app.load_example`, then `docker compose exec db psql -U junicv -c 'select github_login from profile'` shows one row, `example-student`.

### Phase 5: documents

**Result:** the other team member can use everything without asking.

**Files:** changed `README.md`, `CLAUDE.md`

- [x] `README.md`, "Getting started": after the start, run `reset_database` once in a second terminal. Run it again when a table or contract has changed. It deletes all local data
- [x] `CLAUDE.md`, "Commands": the three commands from section 4.4, with **deletes all data** at the first one
- [x] `CLAUDE.md`, "Data and secrets": after a change of a contract, generate the types and commit them together

**Check:** follow "Getting started" in a new clone after `docker compose down` in the first one. Compose uses the project name `junicv` in both, so the database is shared, and `reset_database` deletes its data. **Ask before this check if the database holds data that someone needs.**

## 11. Acceptance

| Done | Criterion | Checked by |
|---|---|---|
| [x] | Pydantic models exist for the form, repository, project, requirement, review, selection and CV text | Phase 1, and the example uses all of them |
| [x] | The 8 tables exist and can be created with one command | Phase 3, checks 1 and 2 |
| [x] | One invented profile with 3 to 5 projects, one posting and one finished CV can be loaded | Phase 4, checks 1 and 2 |
| [x] | The frontend has matching TypeScript types | Phase 2, checks 1 and 2, and the CI job `contracts` |
| [ ] | All CI jobs pass in the pull request | GitHub |
| [x] | The example reads like a believable CV, follows R19 to R21 and contains no real person | Kristiyan Bogdanov |

## 12. Decisions

| Question | Answer | Why |
|---|---|---|
| Are TypeScript types generated or written by hand? | Generated and committed | About 50 types written twice would drift apart |
| How do we change tables later? | Without migrations. Change the class, run `reset_database` | There are no real users. The price is that local data is lost after a change |
| SQLAlchemy or handwritten SQL? | SQLAlchemy 2, not async | Chosen by the team. Not async, because it is easier to explain, and our queries are short |
| Does a CV copy the form or refer to it? | It refers to it | A corrected phone number appears in every CV. The price is that older CVs change with the form |
| What if an entry or project that a CV refers to is gone? | It is left out of the CV | Follows from the decision above. After a newer CV was uploaded, all entries are new, so an older CV has to be run again |
| Is "changed by the user" marked per field or per entry? | Per entry | The quote also belongs to the entry, and no step needs to know the field |
| Do contracts describe the answers of the models? | No, only what is saved | A prompt can change without changing a screen |
| Why is `included` empty and not false at the start? | Empty means that the user has not decided | The decision of the user has to win over a rule, also after GitHub is read again |
| How does a CV notice that the profile has changed? | It compares `cv.proposed_at` with `profile.changed_at` | Needed in step 14 |
| Does the example have four or five projects? | Five | `docs/process.md` has four, and none of them stands only in the CV |
| Does this ticket need tests? | No | There is no process of the user yet. Only crucial processes are tested, as `CLAUDE.md` says |

## 13. Deviations

*Filled in during the implementation. If there are none, write "None".*

| Section or rule | What was done instead | Why | Approved by |
|---|---|---|---|
| 4.5, files | The two AI tasks are in `example/job.py` | The section names no file for them, and both belong to steps of the job | Small, no approval needed |
| 4.5, stored code | `requirements.txt` of `weather-box` has one line. READMEs and source files have 10 to 40 lines | It is a dependency file, and one line is realistic | Small, no approval needed |
| 4.2 `Contract`, 4.3 `create_engine` | Added `hide_input_in_errors=True` and `hide_parameters=True` | Without them the error message of a failed save contains the CV text, and it could get into a log | Kristiyan Bogdanov |
| Phase 5, check | The new clone was made from the local branch, not from GitHub | The branch was not pushed yet | Small, no approval needed |

**Not checked:**

- The CI jobs. They run only in the pull request. The same commands passed locally in the containers.

**For the next tickets:**

- Every ticket that changes the form or the projects sets `profile.changed_at`. Every ticket that makes the suggestions of step 13 sets `cv.proposed_at`.
- Several AI calls can finish at the same time and change the same JSON column, for example two texts of one CV. Load the row with `with_for_update()` before such a change, otherwise one result is lost.
- An `ai_task` always belongs to a profile. T04 can use the example profile for its example steps.
- Similar to Proven in T20 means adding a `UserSource`. The old source stays.
- After a change of the profile, "Run again" also writes the texts of jobs again, except those with `changed_by_user` (step 14).
- Show only what still exists: a CV can refer to a form entry or project that was deleted.
- **Open, before the first endpoint that saves a CV:** two kinds of error messages can still contain saved content: an invalid value in a JSON column with a list, for example `requirements`, and PostgreSQL's own "Failing row contains ...", for example when a required value is missing. Do not write the text of these errors into a log.

---

## Checklist before the status is "ready"

- [x] All paths, names and settings in section 2 exist.
- [x] Every criterion of the issue is in section 11.
- [x] Nothing contradicts `docs/process.md`, and nothing in it is missing for this ticket.
- [x] Every rule in section 5 can be true or false. Section 9 has a test for every crucial process, or says why none is needed.
- [x] Every error in section 8 has an answer for the user.
- [x] Every phase has a check that can be run.
- [x] There are no open questions and no words like "maybe", "etc." or "as needed".
