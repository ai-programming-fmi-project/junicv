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
