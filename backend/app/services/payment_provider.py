
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.models import PaymentProviderTransaction


def submit_refund(
    db: Session,
    order_id: int,
    amount: float,
    idempotency_key: str
) -> PaymentProviderTransaction:
    """
    Simulate submitting a refund to an external payment provider.
    """

    existing = (
        db.query(PaymentProviderTransaction)
        .filter(
            PaymentProviderTransaction.idempotency_key
            == idempotency_key
        )
        .first()
    )

    if existing:
        return existing

    transaction = PaymentProviderTransaction(
        order_id=order_id,
        amount=amount,
        idempotency_key=idempotency_key,
        status="succeeded"
    )

    try:
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        return transaction

    except IntegrityError:
        db.rollback()

        existing = (
            db.query(PaymentProviderTransaction)
            .filter(
                PaymentProviderTransaction.idempotency_key
                == idempotency_key
            )
            .first()
        )

        if existing:
            return existing

        raise


def get_transaction_status(
    db: Session,
    idempotency_key: str
) -> str | None:
    """Look up the provider's recorded transaction status."""

    transaction = (
        db.query(PaymentProviderTransaction)
        .filter(
            PaymentProviderTransaction.idempotency_key
            == idempotency_key
        )
        .first()
    )

    return transaction.status if transaction else None
