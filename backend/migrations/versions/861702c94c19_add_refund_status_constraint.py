
from alembic import op

revision = "861702c94c19"
down_revision = "5599eaa78d20"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_check_constraint(
        "check_refund_status",
        "refunds",
        "status IN ('pending', 'processing', 'succeeded', 'failed')"
    )


def downgrade() -> None:
    op.drop_constraint(
        "check_refund_status",
        "refunds",
        type_="check"
    )
