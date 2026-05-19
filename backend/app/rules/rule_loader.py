from typing import List, Dict, Any
from app.models.base import PricingRule, PricingRuleCondition, PricingRuleAction
from app.models.enums import Operator, ActionType
import json
import logging

logger = logging.getLogger(__name__)


def load_rules_from_dict(data: Dict[str, Any]) -> List[PricingRule]:
    """
    Load rules from a dictionary structure.
    Expected format: {"rules": [rule_dict, ...]}
    Each rule_dict should have: id, name, description, conditions, actions, priority, enabled, scope, created_at, updated_at, version
    """
    rules_data = data.get("rules", [])
    rules = []
    for rule_dict in rules_data:
        try:
            rule = PricingRule(**rule_dict)
            rules.append(rule)
        except Exception as e:
            logger.error(f"Failed to load rule {rule_dict.get('id', 'unknown')}: {e}")
            raise
    return rules


def load_rules_from_json(json_str: str) -> List[PricingRule]:
    """Load rules from a JSON string."""
    data = json.loads(json_str)
    return load_rules_from_dict(data)


def validate_rule_schema(rule_dict: Dict[str, Any]) -> List[str]:
    """
    Validate a rule dictionary against the PricingRule schema.
    Returns a list of error messages (empty if valid).
    """
    errors = []
    required_fields = ["id", "name", "conditions", "actions", "created_at", "updated_at"]
    for field in required_fields:
        if field not in rule_dict:
            errors.append(f"Missing required field: {field}")

    # If we have conditions and actions, validate their structure
    if "conditions" in rule_dict:
        if not isinstance(rule_dict["conditions"], list):
            errors.append("Conditions must be a list")
        else:
            for i, cond in enumerate(rule_dict["conditions"]):
                if not isinstance(cond, dict):
                    errors.append(f"Condition {i} must be a dictionary")
                else:
                    if "field" not in cond:
                        errors.append(f"Condition {i} missing 'field'")
                    if "operator" not in cond:
                        errors.append(f"Condition {i} missing 'operator'")
                    elif cond["operator"] not in [o.value for o in Operator]:
                        errors.append(f"Condition {i} has invalid operator: {cond['operator']}")
                    if "value" not in cond:
                        errors.append(f"Condition {i} missing 'value'")
                    # logical_group is optional, default to "default"

    if "actions" in rule_dict:
        if not isinstance(rule_dict["actions"], list):
            errors.append("Actions must be a list")
        else:
            for i, act in enumerate(rule_dict["actions"]):
                if not isinstance(act, dict):
                    errors.append(f"Action {i} must be a dictionary")
                else:
                    if "action_type" not in act:
                        errors.append(f"Action {i} missing 'action_type'")
                    elif act["action_type"] not in [a.value for a in ActionType]:
                        errors.append(f"Action {i} has invalid action_type: {act['action_type']}")
                    if "value" not in act:
                        errors.append(f"Action {i} missing 'value'")
                    # target_product_id is optional

    return errors


def serialize_rules(rules: List[PricingRule]) -> List[Dict[str, Any]]:
    """Serialize a list of PricingRule objects to a list of dictionaries."""
    return [rule.model_dump() for rule in rules]