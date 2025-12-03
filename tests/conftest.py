import pytest
from app import app


@pytest.fixture
def client():
    """Create test client."""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def sample_csv_content():
    """Sample CSV content for testing."""
    return b"name,email,status\nJohn Doe,john@example.com,active\nJane Doe,jane@example.com,inactive"


@pytest.fixture
def auth_headers():
    """Valid authorization headers."""
    return {"Authorization": "Bearer test-token-123"}

