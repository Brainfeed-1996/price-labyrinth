from fastapi import APIRouter, HTTPException, status, Request, Query
from typing import List, Optional, Dict, Any
import logging
from app.models.base import RuleAuditEntry
from app.governance.audit import AuditLogger

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize audit logger
try:
    _audit_logger = AuditLogger()
    _audit_enabled = True
except Exception as e:
    logger.warning(f"Failed to initialize AuditLogger: {e}")
    _audit_enabled = False
    _audit_logger = None

@router.post("/log", response_model=RuleAuditEntry, status_code=status.HTTP_201_CREATED)
async def log_audit_entry(
    audit_entry: RuleAuditEntry,
    request: Request
):
    """
    Log an audit entry.
    """
    if not _audit_enabled or _audit_logger is None:
        # If audit logging is not available, we just return the entry without storing
        logger.warning("Audit logging is not available, entry not stored")
        return audit_entry

    try:
        # Convert RuleAuditEntry to the format expected by AuditLogger.log_action
        logged_entry = _audit_logger.log_action(
            rule_id=audit_entry.rule_id,
            action=audit_entry.action,
            actor=audit_entry.actor,
            changes=audit_entry.changes,
            prev_version=audit_entry.previous_version
        )
        # The logged_entry is an instance of RequestAuditLog (from audit.py)
        # We need to convert it to RuleAuditEntry for the response.
        # Since they are similar, we can do:
        return RuleAuditEntry(**logged_entry.model_dump())
    except Exception as e:
        logger.error(f"Failed to log audit entry: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.get("/logs", response_model=List[RuleAuditEntry])
async def list_audit_logs(
    rule_id: Optional[str] = Query(None, description="Filter by rule ID"),
    action: Optional[str] = Query(None, description="Filter by action"),
    actor: Optional[str] = Query(None, description="Filter by actor"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of entries to return")
):
    """
    List audit entries with optional filtering.
    """
    if not _audit_enabled or _audit_logger is None:
        return []

    try:
        if rule_id:
            logs = _audit_logger.get_audit_trail(rule_id)
        else:
            logs = _audit_logger.get_all_audit_logs(limit=limit)

        # Apply additional filters
        if action:
            logs = [log for log in logs if log.action == action]
        if actor:
            logs = [log for log in logs if log.actor == actor]

        # Convert to RuleAuditEntry
        return [RuleAuditEntry(**log.model_dump()) for log in logs]
    except Exception as e:
        logger.error(f"Error retrieving audit logs: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.get("/logs/rule/{rule_id}", response_model=List[RuleAuditEntry])
async def get_audit_trail_for_rule(rule_id: str):
    """
    Get the audit trail for a specific rule.
    """
    if not _audit_enabled or _audit_logger is None:
        return []

    try:
        logs = _audit_logger.get_audit_trail(rule_id)
        return [RuleAuditEntry(**log.model_dump()) for log in logs]
    except Exception as e:
        logger.error(f"Error retrieving audit trail for rule {rule_id}: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))