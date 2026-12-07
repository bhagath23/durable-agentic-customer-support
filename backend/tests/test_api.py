
import unittest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database.connection import Base, get_db
from app.database.models import Customer, Order, Ticket


# Create an isolated in-memory SQLite database for testing
TEST_DATABASE_URL = "sqlite://"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


class TestApi(unittest.TestCase):
    def setUp(self):
        Base.metadata.create_all(bind=engine)
        self.db = TestingSessionLocal()

        customer = Customer(name="Test Customer", email="test@example.com")
        self.db.add(customer)
        self.db.flush()

        order = Order(
            customer_id=customer.customer_id,
            amount=2500.0,
            order_status="confirmed",
            payment_status="paid",
            shipping_status="shipped",
        )
        ticket = Ticket(
            customer_id=customer.customer_id,
            issue="Payment issue",
            status="open",
        )
        self.db.add_all([order, ticket])
        self.db.commit()

        def override_get_db():
            yield self.db

        app.dependency_overrides[get_db] = override_get_db
        self.client_context = TestClient(app)
        self.client = self.client_context.__enter__()

    def tearDown(self):
        self.client_context.__exit__(None, None, None)
        app.dependency_overrides.clear()
        self.db.close()
        Base.metadata.drop_all(bind=engine)

    def test_get_order_success(self):
        response = self.client.get("/orders/1")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["order_id"], 1)

    def test_get_order_not_found(self):
        response = self.client.get("/orders/999")
        self.assertEqual(response.status_code, 404)

    def test_get_ticket_success(self):
        response = self.client.get("/tickets/1")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["ticket_id"], 1)

    def test_get_ticket_not_found(self):
        response = self.client.get("/tickets/999")
        self.assertEqual(response.status_code, 404)

    def test_get_customer_orders_success(self):
        response = self.client.get("/customers/1/orders")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["customer_id"], 1)
        self.assertEqual(response.json()["total_orders"], 1)

    def test_get_customer_not_found(self):
        response = self.client.get("/customers/999/orders")
        self.assertEqual(response.status_code, 404)
