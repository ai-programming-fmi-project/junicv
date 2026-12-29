import os
from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, create_engine, make_url, text
from sqlalchemy.orm import Session

from app.reset_database import create_tables


@pytest.fixture(scope="session")
def test_database() -> Iterator[Engine]:
    normal_url = make_url(os.environ["DATABASE_URL"])
    test_url = normal_url.set(database=f"{normal_url.database}_test")

    server = create_engine(normal_url, isolation_level="AUTOCOMMIT")
    with server.connect() as connection:
        connection.execute(text(f'DROP DATABASE IF EXISTS "{test_url.database}" WITH (FORCE)'))
        connection.execute(text(f'CREATE DATABASE "{test_url.database}"'))
    server.dispose()

    engine = create_engine(test_url)
    with engine.begin() as connection:
        create_tables(connection)
    yield engine
    engine.dispose()


@pytest.fixture
def session(test_database: Engine) -> Iterator[Session]:
    with test_database.connect() as connection:
        transaction = connection.begin()
        with Session(connection, join_transaction_mode="create_savepoint") as session:
            yield session
        transaction.rollback()
