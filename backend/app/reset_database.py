from sqlalchemy import Connection, text

from app.database import engine
from app.tables import Base


def create_tables(connection: Connection) -> None:
    connection.execute(text("DROP SCHEMA public CASCADE"))
    connection.execute(text("CREATE SCHEMA public"))
    Base.metadata.create_all(connection)


if __name__ == "__main__":
    with engine.begin() as connection:
        create_tables(connection)
    print(f"Created {len(Base.metadata.tables)} tables.")
