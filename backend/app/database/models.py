from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    DateTime,
    Text,
    CheckConstraint,
    UniqueConstraint,
    JSON,
    func
)

from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from app.database.connection import Base


# ============================================================
# CUSTOMER
# ============================================================

class Customer(Base):

    __tablename__ = "customers"

    customer_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(String(100), nullable=False)

    email = Column(
        String(150),
        unique=True,
        nullable=False
    )

    password_hash = Column(
        String(255),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    orders = relationship(
        "Order",
        back_populates="customer"
    )

    tickets = relationship(
        "Ticket",
        back_populates="customer"
    )

    conversations = relationship(
        "Conversation",
        back_populates="customer"
    )


# ============================================================
# ORDER
# ============================================================

class Order(Base):

    __tablename__ = "orders"

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="check_order_amount_positive"
        ),
    )

    order_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    customer_id = Column(
        Integer,
        ForeignKey("customers.customer_id"),
        nullable=False
    )

    amount = Column(Float, nullable=False)

    order_status = Column(String(30), nullable=False)

    payment_status = Column(String(30), nullable=False)

    shipping_status = Column(String(30), nullable=False)

    refunds = relationship(
        "Refund",
        back_populates="order"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    customer = relationship(
        "Customer",
        back_populates="orders"
    )


# ============================================================
# SUPPORT TICKET
# ============================================================

class Ticket(Base):

    __tablename__ = "tickets"

    ticket_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    customer_id = Column(
        Integer,
        ForeignKey("customers.customer_id"),
        nullable=False
    )

    issue = Column(Text, nullable=False)

    status = Column(
        String(30),
        nullable=False,
        default="open"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    customer = relationship(
        "Customer",
        back_populates="tickets"
    )


# ============================================================
# REFUND
# ============================================================

class Refund(Base):

    __tablename__ = "refunds"

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'processing', 'succeeded', 'failed')",
            name="check_refund_status"
        ),
    )

    refund_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    order_id = Column(
        Integer,
        ForeignKey("orders.order_id"),
        nullable=False
    )

    amount = Column(Float, nullable=False)

    reason = Column(Text, nullable=False)

    status = Column(
        String(30),
        nullable=False,
        default="pending"
    )

    idempotency_key = Column(
        String(100),
        unique=True,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    order = relationship(
        "Order",
        back_populates="refunds"
    )


# ============================================================
# HUMAN APPROVAL
# ============================================================

class Approval(Base):

    __tablename__ = "approvals"

    __table_args__ = (
        CheckConstraint(
            "approval_status IN ('pending', 'approved', 'rejected')",
            name="check_approval_status"
        ),
    )

    approval_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    order_id = Column(
        Integer,
        ForeignKey("orders.order_id"),
        nullable=False
    )

    thread_id = Column(
        String(100),
        nullable=False,
        index=True
    )

    proposed_action = Column(
        String(100),
        nullable=False
    )

    reviewer_id = Column(
        String(100),
        nullable=True
    )

    approval_status = Column(
        String(30),
        nullable=False,
        default="pending"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    reviewed_at = Column(
        DateTime(timezone=True),
        nullable=True
    )


# ============================================================
# PAYMENT PROVIDER TRANSACTION
# ============================================================

class PaymentProviderTransaction(Base):

    __tablename__ = "payment_provider_transactions"

    transaction_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    order_id = Column(
        Integer,
        ForeignKey("orders.order_id"),
        nullable=False
    )

    amount = Column(Float, nullable=False)

    idempotency_key = Column(
        String(100),
        unique=True,
        nullable=False
    )

    status = Column(
        String(30),
        nullable=False,
        default="processing"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


# ============================================================
# CONVERSATION
# ============================================================

class Conversation(Base):

    __tablename__ = "conversations"

    conversation_id = Column(
        String(36),
        primary_key=True
    )

    customer_id = Column(
        Integer,
        ForeignKey("customers.customer_id"),
        nullable=False,
        index=True
    )

    title = Column(
        String(200),
        nullable=False,
        default="New Conversation"
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )

    customer = relationship(
        "Customer",
        back_populates="conversations"
    )

    messages = relationship(
        "ChatMessage",
        back_populates="conversation",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="ChatMessage.message_id"
    )


# ============================================================
# CHAT MESSAGE
# ============================================================

class ChatMessage(Base):

    __tablename__ = "chat_messages"

    __table_args__ = (

        CheckConstraint(
            "role IN ('user', 'assistant')",
            name="check_chat_message_role"
        ),

        UniqueConstraint(
            "thread_id",
            "role",
            name="unique_chat_thread_role"
        ),

    )

    message_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    conversation_id = Column(
        String(36),
        ForeignKey(
            "conversations.conversation_id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    thread_id = Column(
        String(100),
        nullable=False,
        index=True
    )

    role = Column(
        String(20),
        nullable=False
    )

    content = Column(
        Text,
        nullable=False
    )

    message_metadata = Column(
        "metadata",
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
        default=dict
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )

    conversation = relationship(
        "Conversation",
        back_populates="messages"
    )
# ============================================================
# ADMIN
# ============================================================

class Admin(Base):

    __tablename__ = "admins"

    admin_id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(
        String(100),
        nullable=False
    )

    email = Column(
        String(150),
        unique=True,
        nullable=False
    )

    password_hash = Column(
        String(255),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )    