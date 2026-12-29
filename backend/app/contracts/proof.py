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
