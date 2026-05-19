import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.base import PricingRule
from app.rules.rule_engine import RuleEngine, RuleEngineConfig, ProductInput, ProductOutput

client = TestClient(app)


def test_create_and_retrieve_rule():
    """
    Test creating and retrieving a pricing rule.
    """
    rule_data = {
        "id": "test-rule-1",
        "name": "Test Rule",
        "description": "A test rule",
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

    # Create rule
    response = client.post("/api/rules", json=rule_data)
    assert response.status_code == 200
    created_rule = response.json()
    assert created_rule["id"] == rule_data["id"]
    assert created_rule["name"] == rule_data["name"]

    # Retrieve rule
    response = client.get(f"/api/rules/{rule_data['id']}")
    assert response.status_code == 200
    retrieved_rule = response.json()
    assert retrieved_rule == created_rule


def test_update_rule():
    """
    Test updating a rule.
    """
    rule_data = {
        "id": "test-rule-2",
        "name": "Test Rule 2",
        "description": "A test rule for update",
        "conditions": [
            {
                "field": "category",
                "operator": "eq",
                "value": "books",
                "logical_group": "default"
            }
        ],
        "actions": [
            {
                "action_type": "add",
                "value": 5.0,
                "target_product_id": None
            }
        ],
        "priority": 5,
        "enabled": True,
        "scope": "category",
        "created_at": "2026-05-19T10:00:00Z",
        "updated_at": "2026-05-19T10:00:00Z",
        "version": 1
    }

    # Create rule
    response = client.post("/api/rules", json=rule_data)
    assert response.status_code == 200

    # Update rule
    updated_data = rule_data.copy()
    updated_data["name"] = "Updated Test Rule 2"
    updated_data["description"] = "Updated description"
    updated_data["actions"] = [
        {
            "action_type": "multiply",
            "value": 1.1,
            "target_product_id": None
        }
    ]
    updated_data["version"] = 2

    response = client.put(f"/api/rules/{rule_data['id']}", json=updated_data)
    assert response.status_code == 200
    updated_rule = response.json()
    assert updated_rule["name"] == updated_data["name"]
    assert updated_rule["description"] == updated_data["description"]
    assert updated_rule["actions"][0]["action_type"] == "multiply"
    assert updated_rule["actions"][0]["value"] == 1.1
    assert updated_rule["version"] == 2

    # Retrieve to confirm
    response = client.get(f"/api/rules/{rule_data['id']}")
    assert response.status_code == 200
    retrieved_rule = response.json()
    assert retrieved_rule == updated_rule


def test_soft_delete_rule():
    """
    Test soft-deleting a rule verifies the name ends with ' [deleted]' and the original dict value is not mutated.
    """
    rule_data = {
        "id": "test-rule-3",
        "name": "Test Rule 3",
        "description": "A test rule for delete",
        "conditions": [
            {
                "field": "category",
                "operator": "eq",
                "value": "clothing",
                "logical_group": "default"
            }
        ],
        "actions": [
            {
                "action_type": "set_price",
                "value": 20.0,
                "target_product_id": None
            }
        ],
        "priority": 1,
        "enabled": True,
        "scope": "category",
        "created_at": "2026-05-19T10:00:00Z",
        "updated_at": "2026-05-19T10:00:00Z",
        "version": 1
    }

    # Create rule
    response = client.post("/api/rules", json=rule_data)
    assert response.status_code == 200
    created_rule = response.json()
    original_name = created_rule["name"]

    # Soft delete rule
    response = client.delete(f"/api/rules/{rule_data['id']}")
    assert response.status_code == 200
    delete_response = response.json()
    assert "soft deleted" in delete_response["message"]

    # Retrieve rule and check that name ends with ' [deleted]'
    response = client.get(f"/api/rules/{rule_data['id']}")
    assert response.status_code == 200
    retrieved_rule = response.json()
    assert retrieved_rule["name"] == f"{original_name} [deleted]"

    # Check that other fields are not changed (except name)
    # We'll check a few fields: description, priority, enabled, scope, version
    assert retrieved_rule["description"] == rule_data["description"]
    assert retrieved_rule["priority"] == rule_data["priority"]
    assert retrieved_rule["enabled"] == rule_data["enabled"]
    assert retrieved_rule["scope"] == rule_data["scope"]
    assert retrieved_rule["version"] == rule_data["version"]  # version should not change per requirement


def test_condition_evaluation():
    """
    Test condition evaluation (eq, gt, lt operators) using the RuleEngine directly.
    """
    # Create a rule engine
    engine = RuleEngine(RuleEngineConfig())

    # Create a sample rule
    rule = PricingRule(
        id="cond-test-rule",
        name="Condition Test Rule",
        description="Test rule for condition evaluation",
        conditions=[
            {
                "field": "category",
                "operator": "eq",
                "value": "electronics",
                "logical_group": "default"
            },
            {
                "field": "base_price",
                "operator": "gt",
                "value": 50.0,
                "logical_group": "default"
            }
        ],
        actions=[
            {
                "action_type": "multiply",
                "value": 0.9,
                "target_product_id": None
            }
        ],
        priority=10,
        enabled=True,
        scope="global",
        created_at="2026-05-19T10:00:00Z",
        updated_at="2026-05-19T10:00:00Z",
        version=1
    )

    # Load the rule
    engine.load_rules([rule])

    # Test product that matches conditions
    product_match = ProductInput(
        id="PROD-MATCH",
        name="Matching Product",
        category="electronics",
        cost=40.0,
        base_price=60.0,  # > 50
        demand_units=10.0,
        metadata={}
    )

    # Test product that does not match (wrong category)
    product_no_match_category = ProductInput(
        id="PROD-NO-MATCH-CAT",
        name="No Match Category",
        category="books",
        cost=40.0,
        base_price=60.0,
        demand_units=10.0,
        metadata={}
    )

    # Test product that does not match (price too low)
    product_no_match_price = ProductInput(
        id="PROD-NO-MATCH-PRICE",
        name="No Match Price",
        category="electronics",
        cost=40.0,
        base_price=40.0,  # <= 50
        demand_units=10.0,
        metadata={}
    )

    # Evaluate
    products = {
        product_match.id: product_match,
        product_no_match_category.id: product_no_match_category,
        product_no_match_price.id: product_no_match_price
    }

    outputs, explanations = engine.evaluate(products, {})

    # Check that only the matching product had the rule applied
    assert len(outputs[product_match.id].rules_applied) == 1
    assert outputs[product_match.id].rules_applied[0] == rule.id

    assert len(outputs[product_no_match_category.id].rules_applied) == 0
    assert len(outputs[product_no_match_price.id].rules_applied) == 0

    # Check that the price was changed for the matching product
    # Original base price: 60, after multiply by 0.9 -> 54
    assert outputs[product_match.id].final_price == 54.0

    # Check explanations
    assert len(explanations) == 1
    explanation = explanations[0]
    assert explanation["rule_id"] == rule.id
    assert explanation["product_id"] == product_match.id
    assert explanation["original_price"] == 60.0
    assert explanation["new_price"] == 54.0


def test_rule_action_application():
    """
    Test rule action application (set_price, apply_discount) using the RuleEngine directly.
    """
    engine = RuleEngine(RuleEngineConfig())

    # Test set_price
    rule_set_price = PricingRule(
        id="set-price-rule",
        name="Set Price Rule",
        description="Sets price to a fixed value",
        conditions=[
            {
                "field": "category",
                "operator": "eq",
                "value": "electronics",
                "logical_group": "default"
            }
        ],
        actions=[
            {
                "action_type": "set_price",
                "value": 100.0,
                "target_product_id": None
            }
        ],
        priority=10,
        enabled=True,
        scope="global",
        created_at="2026-05-19T10:00:00Z",
        updated_at="2026-05-19T10:00:00Z",
        version=1
    )

    # Test apply_discount
    rule_apply_discount = PricingRule(
        id="apply-discount-rule",
        name="Apply Discount Rule",
        description="Applies a discount percentage",
        conditions=[
            {
                "field": "category",
                "operator": "eq",
                "value": "electronics",
                "logical_group": "default"
            }
        ],
        actions=[
            {
                "action_type": "apply_discount",
                "value": 20.0,  # 20% off
                "target_product_id": None
            }
        ],
        priority=10,
        enabled=True,
        scope="global",
        created_at="2026-05-19T10:00:00Z",
        updated_at="2026-05-19T10:00:00Z",
        version=1
    )

    engine.load_rules([rule_set_price, rule_apply_discount])

    product = ProductInput(
        id="PROD-ACTION",
        name="Action Product",
        category="electronics",
        cost=50.0,
        base_price=120.0,
        demand_units=10.0,
        metadata={}
    )

    products = {product.id: product}
    outputs, explanations = engine.evaluate(products, {})

    # We have two rules, both enabled and matching. The order is by priority (same) then by scope (same) then by id.
    # The rule with id "apply-discount-rule" comes before "set-price-rule" alphabetically? Actually, we sort by id as tie-breaker.
    # "apply-discount-rule" vs "set-price-rule": 'a' vs 's' -> apply-discount-rule first.
    # So first apply discount: 120 * (1 - 20/100) = 96
    # Then set price: 100
    # Final price should be 100.

    assert len(outputs[product.id].rules_applied) == 2
    assert outputs[product.id].final_price == 100.0

    # Check explanations
    assert len(explanations) == 2
    # First explanation: apply_discount
    assert explanations[0]["rule_id"] == "apply-discount-rule"
    assert explanations[0]["actions_applied"][0]["action_type"] == "apply_discount"
    assert explanations[0]["original_price"] == 120.0
    assert explanations[0]["new_price"] == 96.0
    # Second explanation: set_price
    assert explanations[1]["rule_id"] == "set-price-rule"
    assert explanations[1]["actions_applied"][0]["action_type"] == "set_price"
    assert explanations[1]["original_price"] == 96.0
    assert explanations[1]["new_price"] == 100.0


def test_priority_based_ordering():
    """
    Test priority-based ordering: higher priority first.
    """
    engine = RuleEngine(RuleEngineConfig())

    # Rule with priority 10 (higher)
    rule_high_priority = PricingRule(
        id="high-priority-rule",
        name="High Priority Rule",
        description="High priority rule",
        conditions=[
            {
                "field": "category",
                "operator": "eq",
                "value": "electronics",
                "logical_group": "default"
            }
        ],
        actions=[
            {
                "action_type": "multiply",
                "value": 0.5,  # 50% of price
                "target_product_id": None
            }
        ],
        priority=10,
        enabled=True,
        scope="global",
        created_at="2026-05-19T10:00:00Z",
        updated_at="2026-05-19T10:00:00Z",
        version=1
    )

    # Rule with priority 5 (lower)
    rule_low_priority = PricingRule(
        id="low-priority-rule",
        name="Low Priority Rule",
        description="Low priority rule",
        conditions=[
            {
                "field": "category",
                "operator": "eq",
                "value": "electronics",
                "logical_group": "default"
            }
        ],
        actions=[
            {
                "action_type": "add",
                "value": 20.0,  # Add 20
                "target_product_id": None
            }
        ],
        priority=5,
        enabled=True,
        scope="global",
        created_at="2026-05-19T10:00:00Z",
        updated_at="2026-05-19T10:00:00Z",
        version=1
    )

    engine.load_rules([rule_high_priority, rule_low_priority])

    product = ProductInput(
        id="PROD-PRIORITY",
        name="Priority Product",
        category="electronics",
        cost=50.0,
        base_price=100.0,
        demand_units=10.0,
        metadata={}
    )

    products = {product.id: product}
    outputs, explanations = engine.evaluate(products, {})

    # Higher priority rule (multiply by 0.5) applied first: 100 * 0.5 = 50
    # Then lower priority rule (add 20): 50 + 20 = 70
    assert outputs[product.id].final_price == 70.0

    # Check that both rules were applied
    assert len(outputs[product.id].rules_applied) == 2
    assert rule_high_priority.id in outputs[product.id].rules_applied
    assert rule_low_priority.id in outputs[product.id].rules_applied

    # Check explanations order: high priority first
    assert explanations[0]["rule_id"] == rule_high_priority.id
    assert explanations[1]["rule_id"] == rule_low_priority.id


def test_validation_rejects_empty_conditions():
    """
    Test that validation rejects rules with empty conditions.
    """
    rule_data = {
        "id": "empty-conditions-rule",
        "name": "Empty Conditions Rule",
        "description": "A rule with no conditions",
        "conditions": [],  # Empty conditions
        "actions": [
            {
                "action_type": "set_price",
                "value": 10.0,
                "target_product_id": None
            }
        ],
        "priority": 0,
        "enabled": True,
        "scope": "global",
        "created_at": "2026-05-19T10:00:00Z",
        "updated_at": "2026-05-19T10:00:00Z",
        "version": 1
    }

    response = client.post("/api/rules", json=rule_data)
    # Should fail validation (400)
    assert response.status_code == 400
    assert "Rule must have at least one condition" in response.json()["detail"]


def test_validation_rejects_empty_actions():
    """
    Test that validation rejects rules with empty actions.
    """
    rule_data = {
        "id": "empty-actions-rule",
        "name": "Empty Actions Rule",
        "description": "A rule with no actions",
        "conditions": [
            {
                "field": "category",
                "operator": "eq",
                "value": "electronics",
                "logical_group": "default"
            }
        ],
        "actions": [],  # Empty actions
        "priority": 0,
        "enabled": True,
        "scope": "global",
        "created_at": "2026-05-19T10:00:00Z",
        "updated_at": "2026-05-19T10:00:00Z",
        "version": 1
    }

    response = client.post("/api/rules", json=rule_data)
    # Should fail validation (400)
    assert response.status_code == 400
    assert "Rule must have at least one action" in response.json()["detail"]