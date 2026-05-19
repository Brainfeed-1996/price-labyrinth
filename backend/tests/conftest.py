import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def app():
    return TestClient(app)


@pytest.fixture
def sample_rule():
    return {
        "id": "test-rule-1",
        "name": "Test Rule",
        "description": "A test rule for unit testing",
        "conditions": [
            {
                "field": "category",
                "operator": "eq",
                "value": "electronics",
                "logical_group": "default"
            }
        ],
        "actions": [
            {
                "action_type": "multiply",
                "value": 0.9,
                "target_product_id": None
            }
        ],
        "priority": 10,
        "enabled": True,
        "scope": "category",
        "created_at": "2026-05-19T10:00:00Z",
        "updated_at": "2026-05-19T10:00:00Z",
        "version": 1
    }


@pytest.fixture
def sample_product():
    return {
        "id": "PROD-001",
        "name": "Test Product",
        "category": "electronics",
        "cost": 50.0,
        "base_price": 100.0,
        "demand_units": 100.0,
        "metadata": {}
    }


@pytest.fixture
def sample_scenario():
    return {
        "id": "test-scenario-1",
        "name": "Test Scenario",
        "description": "A test scenario for unit testing",
        "rules_to_apply": ["test-rule-1"],
        "price_overrides": {},
        "elasticity_model_id": None,
        "scenario_metadata": {}
    }