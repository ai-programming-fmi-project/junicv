from uuid import uuid4

from pydantic import BaseModel, ConfigDict


class Contract(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        from_attributes=True,
        hide_input_in_errors=True,
        json_schema_serialization_defaults_required=True,
    )


def new_id(prefix: str) -> str:
    return f"{prefix}-{uuid4().hex[:8]}"
