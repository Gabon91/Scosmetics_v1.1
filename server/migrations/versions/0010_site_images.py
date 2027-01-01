"""Store optional uploads for equipment and team cards."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.mysql import MEDIUMBLOB

revision = "0010_site_images"
down_revision = "0009_treatment_images"
branch_labels = None
depends_on = None


def upgrade() -> None:
    for table in ("equipment", "team_members"):
        op.add_column(table, sa.Column("image_version", sa.String(32), nullable=True))
        op.add_column(
            table,
            sa.Column("image_data", sa.LargeBinary().with_variant(MEDIUMBLOB(), "mysql"), nullable=True),
        )


def downgrade() -> None:
    for table in ("team_members", "equipment"):
        op.drop_column(table, "image_data")
        op.drop_column(table, "image_version")
