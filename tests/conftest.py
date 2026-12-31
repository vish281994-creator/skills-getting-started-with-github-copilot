import copy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture(autouse=True)
def reset_activities():
    original = copy.deepcopy(activities)
    yield
    # Restore in place because the routes reference this module-level dict.
    activities.clear()
    activities.update(original)


@pytest.fixture
def client():
    return TestClient(app)
