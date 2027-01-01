"""Ensure both primary team profiles exist and preserve catalog artwork."""

import sqlalchemy as sa
from alembic import op

revision = "0011_primary_team_card_defaults"
down_revision = "0010_site_images"
branch_labels = None
depends_on = None


def upgrade() -> None:
    connection = op.get_bind()
    team = sa.table(
        "team_members",
        sa.column("id", sa.Integer()),
        sa.column("name", sa.String()),
        sa.column("title", sa.String()),
        sa.column("description", sa.Text()),
        sa.column("image_url", sa.String()),
        sa.column("featured", sa.Boolean()),
        sa.column("display_order", sa.Integer()),
        sa.column("pinned_order", sa.Integer()),
        sa.column("active", sa.Boolean()),
    )
    profiles = (
        (
            "סיגל לוי", "מייסדת מכון היופי S.Cosmetics",
            "סיגל הקימה את המכון מתוך אהבה לעולם הטיפוח והאסתטיקה ומתוך אמונה שטיפול מקצועי מתחיל בהקשבה. היא משלבת יחס אישי, ניסיון והתאמה לצרכים הייחודיים של כל מטופלת.",
            "/images/Sigal_Levi.png",
        ),
        (
            "שיראל לוי", "קוסמטיקאית פרה-רפואית",
            "שיראל עוסקת בתחום היופי 5 שנים, מתוך תשוקה לטיפוח ואסתטיקה. היא מתמחה בכלל טיפולי היופי, הסרות שיער בכל חלקי הגוף וטיפולי פנים.",
            "/images/Shirel_Levi.png",
        ),
    )
    for order, (name, title, description, image_url) in enumerate(profiles, start=1):
        profile_id = connection.scalar(sa.select(team.c.id).where(team.c.pinned_order == order))
        if profile_id is None:
            profile_id = connection.scalar(
                sa.select(team.c.id)
                .where(team.c.pinned_order.is_(None), (team.c.name == name) | (team.c.image_url == image_url))
                .order_by(sa.case((team.c.image_url == image_url, 0), else_=1), team.c.id)
                .limit(1)
            )
        flags = {"featured": True, "active": True, "pinned_order": order}
        if profile_id is None:
            connection.execute(team.insert().values(
                name=name, title=title, description=description, image_url=image_url,
                display_order=order - 1, **flags,
            ))
        else:
            connection.execute(team.update().where(team.c.id == profile_id).values(**flags))

    op.add_column(
        "treatments",
        sa.Column("image_url", sa.String(500), nullable=False, server_default="/images/logo-scosmetics.png"),
    )
    treatment = sa.table("treatments", sa.column("name", sa.String()), sa.column("image_url", sa.String()))
    for name, path in (
        ("טיפול זוהר לפנים", "/images/Skin_Treatment.png"),
        ("אנטי אייג׳ינג מתקדם", "/images/Anti_Aging.png"),
        ("הסרת שיער בלייזר", "/images/Hair_Removal.png"),
    ):
        connection.execute(treatment.update().where(treatment.c.name == name).values(image_url=path))


def downgrade() -> None:
    # Keep editable team records when reverting the catalog schema.
    op.drop_column("treatments", "image_url")
