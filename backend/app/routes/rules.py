from fastapi import APIRouter, HTTPException, status, Request
from typing import List, Optional
from app.models.base import PricingRule
from app.rules.rule_loader import load_rules_from_dict, load_rules_from_json, validate_rule_schema, serialize_rules
import logging
import json

logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory store for rules
_rules_store: dict[str, PricingRule] = {}

# Try to import RequestAuditLog for audit logging
try:
    from app.governance.audit import RequestAuditLog, AuditLogger
    _audit_logger = AuditLogger()
    _audit_enabled = True
except ImportError:
    logger.warning("Audit logging not available: app.governance.audit could not be imported")
    _audit_enabled = False

def _log_audit_event(rule_id: str, action: str, actor: str = "system", changes: dict = None, previous_version: int = 0):
    if _audit_enabled and _audit_logger:
        audit_entry = _audit_logger.log_action(
            rule_id=rule_id,
            action=action,
            actor=actor,
            changes=changes or {},
            previous_version=previous_version
        )
        logger.info(f"Audit logged: {audit_entry.id}")
    else:
        logger.debug(f"Audit logging disabled or not available for rule {rule_id} action {action}")

@router.post("", response_model=PricingRule, status_code=status.HTTP_200_OK)
async def create_rule(rule: PricingRule, request: Request):
    """
    Create a pricing rule.
    If a rule with the same ID already exists, return the existing rule (idempotent).
    """
    if rule.id in _rules_store:
        logger.info(f"Rule {rule.id} already exists, returning existing")
        _log_audit_event(rule.id, "attempted_create", actor="system", changes={"existing_rule": _rules_store[rule.id].model_dump()})
        return _rules_store[rule.id]

    # Validate the rule (though Pydantic already did, we can do additional validation)
    errors = validate_rule_schema(rule.model_dump())
    if errors:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Validation errors: {errors}")

    _rules_store[rule.id] = rule
    logger.info(f"Created rule {rule.id}")
    _log_audit_event(rule.id, "created", actor="system", changes=rule.model_dump())
    return rule

@router.get("", response_model=List[PricingRule])
async def list_rules(enabled_only: bool = False, scope: Optional[str] = None):
    """
    List pricing rules.
    Query parameters:
    - enabled_only: if True, only return enabled rules
    - scope: if provided, only return rules with this scope
    """
    rules = list(_rules_store.values())
    if enabled_only:
        rules = [r for r in rules if r.enabled]
    if scope:
        rules = [r for r in rules if r.scope == scope]
    return rules

@router.get("/{rule_id}", response_model=PricingRule)
async def get_rule(rule_id: str):
    """
    Get a pricing rule by ID.
    """
    if rule_id not in _rules_store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Rule {rule_id} not found")
    return _rules_store[rule_id]

@router.put("/{rule_id}", response_model=PricingRule)
async def update_rule(rule_id: str, rule: PricingRule, request: Request):
    """
    Update a pricing rule.
    If the rule does not exist, it will be created (idempotent).
    """
    # Ensure the rule ID matches the path
    if rule.id != rule_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Rule ID in body does not match path")

    # Validate the rule
    errors = validate_rule_schema(rule.model_dump())
    if errors:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Validation errors: {errors}")

    # Check if rule exists to determine if we are creating or updating
    existing_rule = _rules_store.get(rule_id)
    if existing_rule:
        _log_audit_event(rule_id, "updated", actor="system", changes=rule.model_dump(), previous_version=existing_rule.version)
    else:
        _log_audit_event(rule_id, "created", actor="system", changes=rule.model_dump())

    _rules_store[rule_id] = rule
    logger.info(f"Updated rule {rule_id}")
    return rule

@router.delete("/{rule_id}", status_code=status.HTTP_200_OK)
async def delete_rule(rule_id: str):
    """
    Soft delete a rule by setting its name to name + " [deleted]".
    Does not actually remove the rule from the store.
    """
    if rule_id not in _rules_store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Rule {rule_id} not found")

    rule = _rules_store[rule_id]
    # Soft delete: modify the name, but keep the rule in store
    rule.name = f"{rule.name} [deleted]"
    # We do not change any other state (like version, etc.) as per requirement
    # However, we might want to increment version? The requirement says do not mutate any other state.
    # So we leave version and other fields unchanged.

    logger.info(f"Soft deleted rule {rule_id}")
    _log_audit_event(rule_id, "deleted", actor="system", changes={"name": rule.name})
    return {"message": f"Rule {rule_id} soft deleted"}

@router.post("/{rule_id}/enable", response_model=PricingRule)
async def enable_rule(rule_id: str, request: Request):
    """
    Enable a rule.
    """
    if rule_id not in _rules_store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Rule {rule_id} not found")

    rule = _rules_store[rule_id]
    if rule.enabled:
        return rule  # Already enabled

    rule.enabled = True
    logger.info(f"Enabled rule {rule_id}")
    _log_audit_event(rule_id, "enabled", actor="system", changes={"enabled": True})
    return rule

@router.post("/{rule_id}/disable", response_model=PricingRule)
async def disable_rule(rule_id: str, request: Request):
    """
    Disable a rule.
    """
    if rule_id not in _rules_store:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Rule {rule_id} not found")

    rule = _rules_store[rule_id]
    if not rule.enabled:
        return rule  # Already disabled

    rule.enabled = False
    logger.info(f"Disabled rule {rule_id}")
    _log_audit_event(rule_id, "disabled", actor="system", changes={"enabled": False})
    return rule