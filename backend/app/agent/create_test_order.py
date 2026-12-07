
from app.database.connection import SessionLocal
from app.database.models import Order


db = SessionLocal()

try:
    order = Order(
        customer_id=1,
        amount=1800.00,
        order_status="confirmed",
        payment_status="successful",
        shipping_status="processing"
    )

    db.add(order)
    db.commit()
    db.refresh(order)

    print("New test order created!")
    print("Order ID:", order.order_id)
    print("Amount:", order.amount)
    print("Payment status:", order.payment_status)
    print("Shipping status:", order.shipping_status)

finally:
    db.close()
