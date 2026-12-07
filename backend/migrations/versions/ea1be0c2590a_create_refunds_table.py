
"""create refunds table

Revision ID: ea1be0c2590a
Revises: 8d296fbfc655
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = 'ea1be0c2590a'
down_revision: Union[str, Sequence[str], None] = '8d296fbfc655'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'refunds',
        sa.Column('refund_id', sa.Integer(), nullable=False),
        sa.Column('order_id', sa.Integer(), nullable=False),
        sa.Column('amount', sa.Float(), nullable=False),
        sa.Column('reason', sa.Text(), nullable=False),
        sa.Column('status', sa.String(length=30), nullable=False),
        sa.Column('idempotency_key', sa.String(length=100), nullable=False),
        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            server_default=sa.text('now()'),
            nullable=True
        ),
        sa.ForeignKeyConstraint(
            ['order_id'],
            ['orders.order_id']
        ),
        sa.PrimaryKeyConstraint('refund_id'),
        sa.UniqueConstraint('idempotency_key')
    )

    op.create_index(
        'ix_refunds_refund_id',
        'refunds',
        ['refund_id'],
        unique=False
    )


def downgrade() -> None:
    op.drop_index('ix_refunds_refund_id', table_name='refunds')
    op.drop_table('refunds')
