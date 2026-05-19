from typing import List, Dict, Any
from datetime import datetime
from app.models.base import RuleAuditEntry
import logging

logger = logging.getLogger(__name__)


class AuditLogger:
    def __init__(self):
        self._audit_logs: List[RuleAuditEntry] = []

    def log_action(
        self,
        rule_id: str,
        action: str,
        actor: str,
        changes: Dict[str, Any],
        prev_version: int
    ) -> RuleAuditEntry:
        """
        Log an audit action and return the created audit entry.
        """
        audit_entry = RuleAuditEntry(
            id=f"audit_{datetime.now().timestamp()}_{len(self._audit_logs)}",
            rule_id=rule_id,
            action=action,
            actor=actor,
            timestamp=datetime.now(),
            changes=changes,
            previous_version=prev_version
        )
        self._audit_logs.append(audit_entry)
        logger.info(f"Audit logged for rule {rule_id}: {action}")
        return audit_entry

    def get_audit_trail(self, rule_id: str) -> List[RuleAuditEntry]:
        """
        Get all audit entries for a specific rule ID.
        """
        return [log for log in self._audit_logs if log.rule_id == rule_id]

    def get_all_audit_logs(self, limit: int = 100) -> List[RuleAuditEntry]:
        """
        Get all audit entries, most recent first, up to limit.
        """
        # Sort by timestamp descending
        sorted_logs = sorted(self._audit_logs, key=lambda x: x.timestamp, reverse=True)
        return sorted_logs[:limit]