"""Pin and protect the two primary team profiles."""

import sqlalchemy as sa
from alembic import op

revision = "0008_pin_team_profiles"
down_revision = "0007_add_shirel_profile"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("team_members", sa.Column("pinned_order", sa.Integer(), nullable=True))
    op.create_index("ix_team_members_pinned_order", "team_members", ["pinned_order"], unique=True)
    team = sa.table(
        "team_members",
        sa.column("id", sa.Integer),
        sa.column("name", sa.String),
        sa.column("image_url", sa.String),
        sa.column("pinned_order", sa.Integer),
        sa.column("featured", sa.Boolean),
        sa.column("active", sa.Boolean),
    )
    profiles = (
        ("סיגל לוי", "/images/Sigal_Levi.png"),
        ("שיראל לוי", "/images/Shirel_Levi.png"),
    )
    for order, (name, image) in enumerate(profiles, start=1):
        candidate = (
            sa.select(team.c.id)
            .where(team.c.pinned_order.is_(None), sa.or_(team.c.image_url == image, team.c.name == name))
            .order_by(sa.case((team.c.image_url == image, 0), else_=1), team.c.id)
            .limit(1)
            .subquery()
        )
        op.execute(
            team.update()
            .where(team.c.id == sa.select(candidate.c.id).scalar_subquery())
            .values(pinned_order=order, featured=sa.true(), active=sa.true())
        )


def downgrade() -> None:
    op.drop_index("ix_team_members_pinned_order", table_name="team_members")
    op.drop_column("team_members", "pinned_order")
