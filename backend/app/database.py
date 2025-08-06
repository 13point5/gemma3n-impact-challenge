from sqlmodel import SQLModel, create_engine, Session
from sqlalchemy import event
from typing import Generator

# SQLite database URL
DATABASE_URL = "sqlite:///./app.db"

# Create the engine
engine = create_engine(
    DATABASE_URL, echo=True, connect_args={"check_same_thread": False}
)


# Enable foreign key constraints for SQLite
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def create_db_and_tables():
    """Create database and tables"""
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    """Dependency to get database session"""
    with Session(engine) as session:
        yield session
