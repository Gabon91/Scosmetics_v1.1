"""Remove the price column from the treatment catalog."""

import sqlalchemy as sa
from alembic import op

revision = "0006_remove_treatment_price"
down_revision = "0005_team_members"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_column("treatments", "price")


def downgrade() -> None:
    op.add_column(
        "treatments",
        sa.Column("price", sa.Numeric(10, 2), nullable=False, server_default="0"),
    )
