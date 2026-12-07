from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Customer, Order
from app.schemas.order import OrderResponse
from app.security.dependencies import get_current_customer


router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):

    order = (
        db.query(Order)
        .filter(
            Order.order_id == order_id,
            Order.customer_id == customer.customer_id
        )
        .first()
    )

    if order is None:

        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order