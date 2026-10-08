from sqlalchemy.orm import Session
from app.models import AuditLog, User
from typing import Optional, Any
import datetime

def log_audit_event(
    db: Session,
    action: str,
    resource_type: str,
    resource_id: Optional[str] = None,
    user: Optional[User] = None,
    ip_address: Optional[str] = None,
    status: str = "SUCCESS",
    details: Optional[dict[str, Any]] = None
) -> AuditLog:
    """Records a HIPAA/governance audit event for tracking and compliance."""
    audit_entry = AuditLog(
        user_id=user.id if user else None,
        user_email=user.email if user else "anonymous",
        role=user.role.value if user else "UNAUTHENTICATED",
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id else None,
        ip_address=ip_address or "127.0.0.1",
        status=status,
        details=details or {},
        timestamp=datetime.datetime.utcnow()
    )
    db.add(audit_entry)
    db.commit()
    db.refresh(audit_entry)
    return audit_entry
