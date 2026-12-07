"""add customer authentication and admin accounts

Revision ID: e95cad0f4b8c
Revises: 14e8585311bf
Create Date: 2026-12-05 15:09:21.534894
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "e95cad0f4b8c"

down_revision: Union[str, Sequence[str], None] = "14e8585311bf"

branch_labels: Union[str, Sequence[str], None] = None

depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    # ==================================================
    # CREATE ADMIN TABLE
    # ==================================================

    op.create_table(

        "admins",

        sa.Column(
            "admin_id",
            sa.Integer(),
            nullable=False
        ),

        sa.Column(
            "name",
            sa.String(length=100),
            nullable=False
        ),

        sa.Column(
            "email",
            sa.String(length=150),
            nullable=False
        ),

        sa.Column(
            "password_hash",
            sa.String(length=255),
            nullable=False
        ),

        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False
        ),

        sa.PrimaryKeyConstraint("admin_id"),

        sa.UniqueConstraint("email")

    )

    op.create_index(
        op.f("ix_admins_admin_id"),
        "admins",
        ["admin_id"],
        unique=False
    )


    # ==================================================
    # ADD CUSTOMER PASSWORD HASH
    # ==================================================

    op.add_column(

        "customers",

        sa.Column(
            "password_hash",
            sa.String(length=255),
            nullable=True
        )

    )


def downgrade() -> None:

    op.drop_column(
        "customers",
        "password_hash"
    )

    op.drop_index(
        op.f("ix_admins_admin_id"),
        table_name="admins"
    )

    op.drop_table("admins")