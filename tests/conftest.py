import pytest
from fastapi.testclient import TestClient

from billingapi import db
from billingapi.main import app


@pytest.fixture(autouse=True)
def reset_db():
    db.reset()
    yield


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth_risheel():
    return {"Authorization": "Bearer token-risheel-uuid"}


@pytest.fixture
def auth_vaibhav():
    return {"Authorization": "Bearer token-vaibhav-uuid"}


@pytest.fixture
def auth_akhil():
    return {"Authorization": "Bearer token-akhil-uuid"}


@pytest.fixture
def auth_priya():
    return {"Authorization": "Bearer token-priya-uuid"}
