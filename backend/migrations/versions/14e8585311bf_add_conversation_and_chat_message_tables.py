"""add conversation and chat message tables

Revision ID: 14e8585311bf
Revises: a1b49e7d985c
Create Date: 2026-12-05 13:28:51.296199
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "14e8585311bf"

down_revision: Union[str, Sequence[str], None] = "a1b49e7d985c"

branch_labels: Union[str, Sequence[str], None] = None

depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    # ==================================================
    # CREATE CONVERSATIONS TABLE
    # ==================================================

    op.create_table(

        "conversations",

        sa.Column(
            "conversation_id",
            sa.String(length=36),
            nullable=False
        ),

        sa.Column(
            "customer_id",
            sa.Integer(),
            nullable=False
        ),

        sa.Column(
            "title",
            sa.String(length=200),
            nullable=False
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False
        ),

        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False
        ),

        sa.ForeignKeyConstraint(
            ["customer_id"],
            ["customers.customer_id"]
        ),

        sa.PrimaryKeyConstraint("conversation_id")

    )

    op.create_index(
        op.f("ix_conversations_customer_id"),
        "conversations",
        ["customer_id"],
        unique=False
    )


    # ==================================================
    # CREATE CHAT MESSAGES TABLE
    # ==================================================

    op.create_table(

        "chat_messages",

        sa.Column(
            "message_id",
            sa.Integer(),
            nullable=False
        ),

        sa.Column(
            "conversation_id",
            sa.String(length=36),
            nullable=False
        ),

        sa.Column(
            "thread_id",
            sa.String(length=100),
            nullable=False
        ),

        sa.Column(
            "role",
            sa.String(length=20),
            nullable=False
        ),

        sa.Column(
            "content",
            sa.Text(),
            nullable=False
        ),

        sa.Column(
            "metadata",
            sa.JSON().with_variant(
                postgresql.JSONB(astext_type=sa.Text()),
                "postgresql"
            ),
            nullable=False
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False
        ),

        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False
        ),

        sa.CheckConstraint(
            "role IN ('user', 'assistant')",
            name="check_chat_message_role"
        ),

        sa.ForeignKeyConstraint(
            ["conversation_id"],
            ["conversations.conversation_id"],
            ondelete="CASCADE"
        ),

        sa.PrimaryKeyConstraint("message_id"),

        sa.UniqueConstraint(
            "thread_id",
            "role",
            name="unique_chat_thread_role"
        )

    )

    op.create_index(
        op.f("ix_chat_messages_conversation_id"),
        "chat_messages",
        ["conversation_id"],
        unique=False
    )

    op.create_index(
        op.f("ix_chat_messages_message_id"),
        "chat_messages",
        ["message_id"],
        unique=False
    )

    op.create_index(
        op.f("ix_chat_messages_thread_id"),
        "chat_messages",
        ["thread_id"],
        unique=False
    )


def downgrade() -> None:

    # Remove chat messages first because of the foreign key.

    op.drop_index(
        op.f("ix_chat_messages_thread_id"),
        table_name="chat_messages"
    )

    op.drop_index(
        op.f("ix_chat_messages_message_id"),
        table_name="chat_messages"
    )

    op.drop_index(
        op.f("ix_chat_messages_conversation_id"),
        table_name="chat_messages"
    )

    op.drop_table("chat_messages")

    op.drop_index(
        op.f("ix_conversations_customer_id"),
        table_name="conversations"
    )

    op.drop_table("conversations")