import os
from dotenv import load_dotenv

load_dotenv()

os.environ['DB_URL'] = os.environ['TEST_DATABASE_URL']
os.environ['SECRET_KEY'] = 'test-secret-key-for-testing-only'



from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


test_engine = create_engine(os.environ['DB_URL'])

from app.database import get_db, Base
from app.main import app
from fastapi.testclient import TestClient
import pytest
from app import models


@pytest.fixture(scope="session")
def setup_database():
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def db_session(setup_database):
    conn = test_engine.connect()
    transaction = conn.begin()

    TestingSessiobLocal = sessionmaker(
        bind=conn,
        autoflush=False,
        join_transaction_mode= "create_savepoint"
    )

    session = TestingSessiobLocal()

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        conn.close()


@pytest.fixture(scope="function")
def client(db_session):

    def override_getdb():
        yield db_session

    app.dependency_overrides[get_db] = override_getdb

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture 
def user_data():
    return {
        "username": "testUser",
        "password": "testPassword"
    }


@pytest.fixture
def registered_user(client, user_data):
    response = client.post(
        "/users/register",
        json= user_data
    )

    assert response.status_code == 201

    return user_data


@pytest.fixture
def auth_header(client, registered_user):

    response = client.post(
        "/users/token",
        data={
            "username": registered_user["username"],
            "password": registered_user["password"]
        }
    )

    assert response.status_code == 200
    return response.json()['access_token']

