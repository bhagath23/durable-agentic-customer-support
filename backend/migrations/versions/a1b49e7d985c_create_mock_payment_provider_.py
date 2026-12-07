
from alembic import op
import sqlalchemy as sa

revision = "a1b49e7d985c"
down_revision = "861702c94c19"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "payment_provider_transactions",
        sa.Column("transaction_id", sa.Integer(), primary_key=True),
        sa.Column(
            "order_id",
            sa.Integer(),
            sa.ForeignKey("orders.order_id"),
            nullable=False
        ),
        sa.Column("amount", sa.Float(), nullable=False),
        sa.Column("idempotency_key", sa.String(100), nullable=False),
        sa.Column("status", sa.String(30), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()")
        ),
        sa.UniqueConstraint("idempotency_key")
    )

    op.create_index(
        "ix_payment_provider_transactions_transaction_id",
        "payment_provider_transactions",
        ["transaction_id"],
        unique=False
    )


def downgrade() -> None:
    op.drop_index(
        "ix_payment_provider_transactions_transaction_id",
        table_name="payment_provider_transactions"
    )
    op.drop_table("payment_provider_transactions")
