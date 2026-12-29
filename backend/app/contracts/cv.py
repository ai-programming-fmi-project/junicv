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
