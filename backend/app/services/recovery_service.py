
from sqlalchemy.orm import Session

from app.database.models import Refund
from app.services.refund_service import execute_refund


def recover_pending_refunds(db: Session) -> dict:
    refunds = (
        db.query(Refund)
        .filter(Refund.status == "processing")
        .all()
    )

    recovered = 0
    failed = 0

    for refund in refunds:
        try:
            result = execute_refund(
                db=db,
                order_id=refund.order_id,
                reason=refund.reason,
                approval_status="approved"
            )

            if result.status == "succeeded":
                recovered += 1
            elif result.status == "failed":
                failed += 1

        except Exception:
            db.rollback()
            failed += 1

    return {
        "checked": len(refunds),
        "recovered": recovered,
        "failed": failed
    }
