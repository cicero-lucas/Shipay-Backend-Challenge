import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Connection

from api.src.main import app
from api.src.db.session import get_db
from api.src.db.tables import metadata, roles

TEST_DATABASE_URL = "sqlite://"  # in-memory


@pytest.fixture(scope="session")
def db_engine():
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(conn, _):
        conn.execute("PRAGMA foreign_keys=ON")

    metadata.create_all(engine)
    yield engine
    metadata.drop_all(engine)


@pytest.fixture()
def db_conn(db_engine) -> Connection:
    with db_engine.connect() as conn:
        yield conn
        conn.rollback()


@pytest.fixture()
def client(db_conn: Connection) -> TestClient:
    app.dependency_overrides[get_db] = lambda: db_conn
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture()
def seed_role(db_conn: Connection):
    """Returns a factory that inserts a role and returns its id."""
    def _factory(description: str = "admin") -> int:
        result = db_conn.execute(roles.insert().values(description=description))
        db_conn.commit()
        return result.lastrowid
    return _factory
