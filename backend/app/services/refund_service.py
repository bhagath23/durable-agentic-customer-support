
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.models import Order, Refund
from app.services.payment_provider import (
    submit_refund,
    get_transaction_status
)


def execute_refund(
    db: Session,
    order_id: int,
    reason: str,
    approval_status: str
) -> Refund:

    if approval_status != "approved":
        raise ValueError("Refund requires human approval.")

    order = (
        db.query(Order)
        .filter(Order.order_id == order_id)
        .with_for_update()
        .first()
    )

    if order is None:
        raise ValueError("Order not found.")

    idempotency_key = f"refund-order-{order_id}"

    refund = (
        db.query(Refund)
        .filter(Refund.idempotency_key == idempotency_key)
        .first()
    )

    if refund is None:
        if order.payment_status.lower() != "successful":
            raise ValueError("Payment was not successful.")

        if order.shipping_status.lower() in ["shipped", "delivered"]:
            raise ValueError("Order is not eligible for a refund.")

        refund = Refund(
            order_id=order_id,
            amount=order.amount,
            reason=reason,
            status="processing",
            idempotency_key=idempotency_key
        )

        try:
            db.add(refund)
            db.commit()
            db.refresh(refund)

        except IntegrityError:
            db.rollback()
            refund = (
                db.query(Refund)
                .filter(Refund.idempotency_key == idempotency_key)
                .first()
            )

            if refund is None:
                raise

    if refund.status == "succeeded":
        return refund

    if refund.status == "failed":
        return refund

    # Check the provider before attempting another submission.
    provider_status = get_transaction_status(
        db,
        idempotency_key
    )

    if provider_status is None:
        transaction = submit_refund(
            db=db,
            order_id=order_id,
            amount=refund.amount,
            idempotency_key=idempotency_key
        )
        provider_status = transaction.status

    if provider_status == "succeeded":
        refund.status = "succeeded"
    elif provider_status == "failed":
        refund.status = "failed"
    else:
        refund.status = "processing"

    db.commit()
    db.refresh(refund)

    return refund
