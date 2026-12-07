from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Customer, Order
from app.schemas.customer import CustomerOrdersResponse
from app.security.dependencies import get_current_customer


router = APIRouter(
    prefix="/customers",
    tags=["Customers"]
)


# ============================================================
# GET AUTHENTICATED CUSTOMER'S ORDERS
# ============================================================

@router.get("/me/orders")
def get_my_orders(
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):

    orders = (
        db.query(Order)
        .filter(
            Order.customer_id == customer.customer_id
        )
        .order_by(Order.created_at.desc())
        .all()
    )

    return {
        "customer_id": customer.customer_id,
        "customer_name": customer.name,
        "total_orders": len(orders),
        "orders": [
            {
                "order_id": order.order_id,
                "amount": order.amount,
                "order_status": order.order_status,
                "payment_status": order.payment_status,
                "shipping_status": order.shipping_status,
                "created_at": order.created_at
            }
            for order in orders
        ]
    }


# ============================================================
# GET ORDERS BY CUSTOMER ID (PROTECTED)
# ============================================================

@router.get(
    "/{customer_id}/orders",
    response_model=CustomerOrdersResponse
)
def get_customer_orders(
    customer_id: int,
    customer: Customer = Depends(get_current_customer),
    db: Session = Depends(get_db)
):

    if customer.customer_id != customer_id:

        raise HTTPException(
            status_code=403,
            detail="You cannot access another customer's orders."
        )

    orders = (
        db.query(Order)
        .filter(
            Order.customer_id == customer.customer_id
        )
        .order_by(Order.created_at.desc())
        .all()
    )

    return {
        "customer_id": customer.customer_id,
        "total_orders": len(orders),
        "orders": orders
    }