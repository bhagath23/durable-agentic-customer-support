
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.database.models import Approval


def create_approval(
    db: Session,
    order_id: int,
    thread_id: str,
    proposed_action: str = "refund"
) -> Approval:

    approval = Approval(
        order_id=order_id,
        thread_id=thread_id,
        proposed_action=proposed_action,
        approval_status="pending"
    )

    db.add(approval)
    db.commit()
    db.refresh(approval)

    return approval


def update_approval(
    db: Session,
    approval_id: int,
    reviewer_id: str,
    decision: str
) -> Approval:

    if decision not in ["approved", "rejected"]:
        raise ValueError("Invalid approval decision.")

    approval = (
        db.query(Approval)
        .filter(Approval.approval_id == approval_id)
        .with_for_update()
        .first()
    )

    if approval is None:
        raise ValueError("Approval record not found.")

    if approval.approval_status != "pending":
        raise ValueError("This approval has already been reviewed.")

    approval.approval_status = decision
    approval.reviewer_id = reviewer_id
    approval.reviewed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(approval)

    return approval
