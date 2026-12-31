"""Add Shirel's featured profile to existing team catalogs."""

import sqlalchemy as sa
from alembic import op

revision = "0007_add_shirel_profile"
down_revision = "0006_remove_treatment_price"
branch_labels = None
depends_on = None


def upgrade() -> None:
    team = sa.table(
        "team_members",
        sa.column("name", sa.String),
        sa.column("title", sa.String),
        sa.column("description", sa.Text),
        sa.column("image_url", sa.String),
        sa.column("featured", sa.Boolean),
        sa.column("display_order", sa.Integer),
        sa.column("active", sa.Boolean),
    )
    name = "שיראל לוי"
    image = "/images/Shirel_Levi.png"
    matching_profile = sa.case(
        (sa.or_(team.c.name == name, team.c.image_url == image), 1),
    )
    featured_order = sa.case(
        (sa.and_(team.c.featured.is_(True), team.c.active.is_(True)), team.c.display_order),
    )
    profile = sa.select(
        sa.literal(name),
        sa.literal("קוסמטקאית פרה-רפואית"),
        sa.literal(
            "שיראל עוסקת בתחום היופי 5 שנים, מתוך תשוקה לטיפוח ואסתטיקה. "
            "היא מתמחה בכלל טיפולי היופי, הסרות שיער בכל חלקי הגוף וטיפולי פנים."
        ),
        sa.literal(image),
        sa.true(),
        sa.func.coalesce(sa.func.max(featured_order), 0) + 1,
        sa.true(),
    ).select_from(team).having(sa.func.count() > 0, sa.func.count(matching_profile) == 0)
    op.execute(team.insert().from_select(list(team.c.keys()), profile))


def downgrade() -> None:
    # This is editable CMS content, so do not discard it on downgrade.
    pass
