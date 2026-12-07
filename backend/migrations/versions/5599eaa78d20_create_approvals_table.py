
"""create approvals table

Revision ID: 5599eaa78d20
Revises: ea1be0c2590a
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '5599eaa78d20'
down_revision: Union[str, Sequence[str], None] = 'ea1be0c2590a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'approvals',
        sa.Column('approval_id', sa.Integer(), nullable=False),
        sa.Column('order_id', sa.Integer(), nullable=False),
        sa.Column('thread_id', sa.String(length=100), nullable=False),
        sa.Column('proposed_action', sa.String(length=100), nullable=False),
        sa.Column('reviewer_id', sa.String(length=100), nullable=True),
        sa.Column('approval_status', sa.String(length=30), nullable=False),
        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            server_default=sa.text('now()'),
            nullable=True
        ),
        sa.Column('reviewed_at', sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "approval_status IN ('pending', 'approved', 'rejected')",
            name='check_approval_status'
        ),
        sa.ForeignKeyConstraint(['order_id'], ['orders.order_id']),
        sa.PrimaryKeyConstraint('approval_id')
    )

    op.create_index(
        'ix_approvals_approval_id',
        'approvals',
        ['approval_id'],
        unique=False
    )

    op.create_index(
        'ix_approvals_thread_id',
        'approvals',
        ['thread_id'],
        unique=False
    )


def downgrade() -> None:
    op.drop_index('ix_approvals_thread_id', table_name='approvals')
    op.drop_index('ix_approvals_approval_id', table_name='approvals')
    op.drop_table('approvals')
