import os
import tempfile
from pathlib import Path

import pytest

# Set configuration before importing the application or database modules.
_test_directory = tempfile.TemporaryDirectory(prefix="group17-tests-")
os.environ["DATABASE_URL"] = os.getenv(
    "TEST_DATABASE_URL", f"sqlite:///{Path(_test_directory.name) / 'test.db'}"
)

from ..dependencies.database import Base, engine
from ..main import app
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(app) as test_client:
        yield test_client
