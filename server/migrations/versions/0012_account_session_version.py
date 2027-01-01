"""Support invalidating an account's sessions after password changes."""

import sqlalchemy as sa
from alembic import op

revision = "0012_account_session_version"
down_revision = "0011_primary_team_card_defaults"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("session_version", sa.String(32), nullable=True))


def downgrade() -> None:
    op.drop_column("users", "session_version")
