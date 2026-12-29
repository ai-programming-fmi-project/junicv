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
