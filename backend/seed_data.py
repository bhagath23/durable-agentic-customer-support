
from app.database.connection import SessionLocal
from app.database.models import Customer, Order, Ticket


def seed_database():

    db = SessionLocal()

    try:
        # Avoid inserting duplicate sample records
        if db.query(Customer).first():
            print("Database already contains customers. Skipping seed.")
            return

        # 1. Customers
        customers = [
            Customer(name="Rahul", email="rahul@gmail.com"),
            Customer(name="Priya", email="priya@gmail.com"),
            Customer(name="Arjun", email="arjun@gmail.com"),
            Customer(name="Sneha", email="sneha@gmail.com"),
            Customer(name="Kiran", email="kiran@gmail.com"),
            Customer(name="Ananya", email="ananya@gmail.com"),
            Customer(name="Vikram", email="vikram@gmail.com"),
            Customer(name="Meera", email="meera@gmail.com"),
            Customer(name="Rohit", email="rohit@gmail.com"),
            Customer(name="Divya", email="divya@gmail.com"),
        ]

        db.add_all(customers)
        db.flush()

        # 2. Orders
        orders = [
            Order(customer_id=1, amount=2500, order_status="confirmed",
                  payment_status="successful", shipping_status="shipped"),

            Order(customer_id=2, amount=1800, order_status="pending",
                  payment_status="failed", shipping_status="not_started"),

            Order(customer_id=1, amount=3200, order_status="confirmed",
                  payment_status="successful", shipping_status="delayed"),

            Order(customer_id=3, amount=4500, order_status="confirmed",
                  payment_status="successful", shipping_status="delivered"),

            Order(customer_id=4, amount=1200, order_status="cancelled",
                  payment_status="refunded", shipping_status="not_started"),

            Order(customer_id=5, amount=5600, order_status="confirmed",
                  payment_status="successful", shipping_status="processing"),

            Order(customer_id=6, amount=900, order_status="pending",
                  payment_status="pending", shipping_status="not_started"),

            Order(customer_id=7, amount=2100, order_status="confirmed",
                  payment_status="successful", shipping_status="shipped"),

            Order(customer_id=8, amount=3300, order_status="confirmed",
                  payment_status="successful", shipping_status="delayed"),

            Order(customer_id=9, amount=1500, order_status="confirmed",
                  payment_status="successful", shipping_status="delivered"),

            Order(customer_id=10, amount=2700, order_status="confirmed",
                  payment_status="successful", shipping_status="processing"),

            Order(customer_id=2, amount=4200, order_status="confirmed",
                  payment_status="successful", shipping_status="shipped"),

            Order(customer_id=3, amount=1900, order_status="cancelled",
                  payment_status="refunded", shipping_status="not_started"),

            Order(customer_id=4, amount=2800, order_status="confirmed",
                  payment_status="successful", shipping_status="delivered"),

            Order(customer_id=5, amount=3500, order_status="pending",
                  payment_status="successful", shipping_status="not_started"),

            Order(customer_id=6, amount=1100, order_status="confirmed",
                  payment_status="successful", shipping_status="shipped"),

            Order(customer_id=7, amount=4900, order_status="confirmed",
                  payment_status="successful", shipping_status="delayed"),

            Order(customer_id=8, amount=800, order_status="cancelled",
                  payment_status="refunded", shipping_status="not_started"),

            Order(customer_id=9, amount=2400, order_status="confirmed",
                  payment_status="successful", shipping_status="processing"),

            Order(customer_id=10, amount=1700, order_status="confirmed",
                  payment_status="successful", shipping_status="delivered"),
        ]

        db.add_all(orders)

        # 3. Support tickets
        tickets = [
            Ticket(customer_id=1, issue="Payment deducted but order not confirmed"),
            Ticket(customer_id=2, issue="Payment failed but amount was deducted"),
            Ticket(customer_id=3, issue="Where is my order?"),
            Ticket(customer_id=4, issue="Requesting refund for cancelled order"),
            Ticket(customer_id=5, issue="Order has not been shipped yet"),
            Ticket(customer_id=6, issue="Payment is still pending"),
            Ticket(customer_id=7, issue="My delivery is delayed"),
            Ticket(customer_id=8, issue="Refund not received"),
            Ticket(customer_id=9, issue="Need an update on my order"),
            Ticket(customer_id=10, issue="When will my order arrive?"),
        ]

        db.add_all(tickets)

        db.commit()

        print("Sample data inserted successfully!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
