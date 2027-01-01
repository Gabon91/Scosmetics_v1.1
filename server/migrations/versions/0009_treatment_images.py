"""Store optional uploaded images with their treatments."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.mysql import MEDIUMBLOB

revision = "0009_treatment_images"
down_revision = "0008_pin_team_profiles"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("treatments", sa.Column("image_version", sa.String(32), nullable=True))
    op.add_column(
        "treatments",
        sa.Column("image_data", sa.LargeBinary().with_variant(MEDIUMBLOB(), "mysql"), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("treatments", "image_data")
    op.drop_column("treatments", "image_version")
