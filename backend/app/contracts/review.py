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
