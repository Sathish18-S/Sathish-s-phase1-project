from sqlalchemy.orm import Session
from app.models import Notification
from typing import Optional

def send_notification(
    db: Session,
    user_id: int,
    title: str,
    message: str,
    category: str = "GENERAL",
    link: Optional[str] = None
) -> Notification:
    """Creates an in-app notification for a user."""
    notif = Notification(
        user_id=user_id,
        title=title,
        message=message,
        category=category,
        is_read=False,
        link=link
    )
    db.add(notif)
    db.commit()
    db.refresh(notif)
    return notif
