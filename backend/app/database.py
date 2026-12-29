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


engine = create_engine(os.environ["DATABASE_URL"], hide_parameters=True)
SessionLocal = sessionmaker(engine)


def get_session() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session
