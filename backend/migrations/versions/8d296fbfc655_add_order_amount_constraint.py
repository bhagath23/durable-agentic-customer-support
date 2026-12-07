
"""add order amount constraint

Revision ID: 8d296fbfc655
Revises:
Create Date: 2026-11-30 15:50:15.937377
"""

from typing import Sequence, Union

from alembic import op  # type: ignore[reportMissingImports]
import sqlalchemy as sa


revision: str = '8d296fbfc655'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Prevent zero or negative order amounts
    op.create_check_constraint(
        "check_order_amount_positive",
        "orders",
        "amount > 0"
    )

    # Prevent NULL ticket statuses
    op.alter_column(
        "tickets",
        "status",
        existing_type=sa.VARCHAR(length=30),
        nullable=False
    )


def downgrade() -> None:
    # Remove the order amount constraint
    op.drop_constraint(
        "check_order_amount_positive",
        "orders",
        type_="check"
    )

    # Allow NULL ticket statuses again
    op.alter_column(
        "tickets",
        "status",
        existing_type=sa.VARCHAR(length=30),
        nullable=True
    )
