import tempfile
from pathlib import Path
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect, MetaData, select, Table

SERVER_ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("has_existing_profile", [False, True])
def test_migrations_create_expected_schema_and_can_downgrade(has_existing_profile: bool) -> None:
    database_path = Path(tempfile.gettempdir()) / f"migration-{uuid4().hex}.db"
    database_url = f"sqlite:///{database_path.as_posix()}"

    alembic_config = Config(str(SERVER_ROOT / "alembic.ini"))
    alembic_config.set_main_option(
        "script_location",
        str(SERVER_ROOT / "migrations"),
    )
    alembic_config.set_main_option("sqlalchemy.url", database_url)

    engine = None
    try:
        command.upgrade(alembic_config, "0006_remove_treatment_price")
        engine = create_engine(database_url)
        team = Table("team_members", MetaData(), autoload_with=engine)
        if has_existing_profile:
            with engine.begin() as connection:
                connection.execute(team.insert().values(
                    name="סיגל לוי",
                    title="מייסדת",
                    description="תיאור קיים",
                    image_url="/images/Sigal_Levi.png",
                    featured=True,
                    display_order=5,
                ))

        command.upgrade(alembic_config, "head")
        team = Table("team_members", MetaData(), autoload_with=engine)
        with engine.connect() as connection:
            profiles = connection.execute(
                select(team.c.name, team.c.description, team.c.image_url, team.c.pinned_order)
                .where(team.c.featured.is_(True), team.c.active.is_(True))
                .order_by(team.c.pinned_order)
            ).all()
        assert [profile.name for profile in profiles] == ["סיגל לוי", "שיראל לוי"]
        if has_existing_profile:
            assert profiles[0].description == "תיאור קיים"
        assert profiles[1].image_url == "/images/Shirel_Levi.png"
        assert [profile.pinned_order for profile in profiles] == [1, 2]

        inspector = inspect(engine)

        assert set(inspector.get_table_names()) == {
            "alembic_version",
            "appointments",
            "beautician_treatments",
            "beautician_working_hours",
            "beauticians",
            "equipment",
            "equipment_treatments",
            "order_items",
            "orders",
            "package_treatments",
            "packages",
            "site_content",
            "team_members",
            "treatments",
            "user_packages",
            "users",
            "waitlist",
        }
        assert {column["name"] for column in inspector.get_columns("users")} == {
            "id",
            "first_name",
            "last_name",
            "email",
            "phone",
            "password_hash",
            "session_version",
            "role",
            "active",
            "created_at",
        }
        assert any(
            index["name"] == "ix_users_email" and index["unique"]
            for index in inspector.get_indexes("users")
        )
        treatment_constraints = {
            constraint["name"]
            for constraint in inspector.get_check_constraints("treatments")
        }
        assert (
            "ck_treatments_duration_15_minute_increment"
            in treatment_constraints
        )
        assert "price" not in {
            column["name"] for column in inspector.get_columns("treatments")
        }
        for table in ("treatments", "equipment", "team_members"):
            image_columns = {
                column["name"]: column["nullable"] for column in inspector.get_columns(table)
                if column["name"] in {"image_version", "image_data"}
            }
            assert image_columns == {"image_version": True, "image_data": True}
        assert {
            column["name"]
            for column in inspector.get_columns("appointments")
        } == {
            "id",
            "customer_id",
            "beautician_id",
            "treatment_id",
            "user_package_id",
            "start_time",
            "end_time",
            "status",
            "created_at",
            "completed_at",
        }
        appointment_indexes = {
            index["name"] for index in inspector.get_indexes("appointments")
        }
        assert "ix_appointments_beautician_start" in appointment_indexes
        assert "ix_appointments_treatment_start" in appointment_indexes

        engine.dispose()
        engine = None
        command.downgrade(alembic_config, "0001_initial_schema")

        engine = create_engine(database_url)
        inspector = inspect(engine)
        assert set(inspector.get_table_names()) == {
            "alembic_version",
            "treatments",
            "users",
        }
        assert not {
            constraint["name"]
            for constraint in inspector.get_check_constraints("treatments")
        }
        assert "price" in {
            column["name"] for column in inspector.get_columns("treatments")
        }
    finally:
        if engine is not None:
            engine.dispose()
        database_path.unlink(missing_ok=True)
