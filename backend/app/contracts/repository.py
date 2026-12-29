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
