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
