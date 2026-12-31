from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete

from app.core.security import hash_password
from app.core.tokens import issue_token_pair
from app.db.session import SessionLocal
from app.main import app
from app.models.user import User, UserRole

PASSWORD = "StrongPassword123!"


@pytest.fixture
def cms_context():
    suffix = uuid4().hex
    with SessionLocal() as session:
        admin = User(
            first_name="CMS",
            last_name="Admin",
            email=f"cms-admin-{suffix}@example.com",
            phone="050-0000000",
            password_hash=hash_password(PASSWORD),
            role=UserRole.ADMIN,
        )
        customer = User(
            first_name="Former",
            last_name="Customer",
            email=f"former-customer-{suffix}@example.com",
            phone="050-0000001",
            password_hash=hash_password(PASSWORD),
            role=UserRole.CUSTOMER,
        )
        session.add_all([admin, customer])
        session.commit()
        context = {
            "admin_id": admin.id,
            "admin_email": admin.email,
            "customer_id": customer.id,
            "customer_email": customer.email,
            "customer_token": issue_token_pair(customer.id, customer.role).access_token,
        }
    try:
        with TestClient(app) as client:
            yield client, context
    finally:
        with SessionLocal() as session:
            session.execute(
                delete(User).where(
                    User.id.in_([context["admin_id"], context["customer_id"]])
                )
            )
            session.commit()


def test_public_registration_and_customer_features_are_not_exposed(cms_context) -> None:
    client, _ = cms_context
    assert client.post("/api/v1/auth/register", json={}).status_code == 404
    assert client.get("/api/v1/appointments/availability").status_code == 404
    assert client.get("/api/v1/packages").status_code == 404
    assert client.get("/api/v1/me/appointments").status_code == 404
    assert client.get("/api/v1/waitlist").status_code == 404
    assert client.get("/api/v1/staff/dashboard").status_code == 404


def test_only_administrator_can_log_in_to_cms(cms_context) -> None:
    client, context = cms_context
    customer = client.post(
        "/api/v1/auth/login",
        json={"email": context["customer_email"], "password": PASSWORD},
    )
    assert customer.status_code == 403
    assert customer.json() == {"detail": "Administrator access required"}

    admin = client.post(
        "/api/v1/auth/login",
        json={"email": context["admin_email"], "password": PASSWORD},
    )
    assert admin.status_code == 200
    access_token = admin.json()["access_token"]
    profile = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert profile.status_code == 200
    assert profile.json()["role"] == "admin"


def test_cms_rejects_old_customer_token(cms_context) -> None:
    client, context = cms_context
    response = client.get(
        "/api/v1/cms/content",
        headers={"Authorization": f"Bearer {context['customer_token']}"},
    )
    assert response.status_code == 403


def test_admin_can_create_and_edit_treatment_without_price(cms_context) -> None:
    client, context = cms_context
    login = client.post(
        "/api/v1/auth/login",
        json={"email": context["admin_email"], "password": PASSWORD},
    )
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    treatments = "/api/v1/cms/treatments"
    created = client.post(
        treatments,
        headers=headers,
        json={
            "name": "Test treatment",
            "category": "Test category",
            "description": "Test description",
            "duration_minutes": 30,
            "active": False,
        },
    )
    assert created.status_code == 201
    assert "price" not in created.json()

    updated = client.patch(
        f"{treatments}/{created.json()['id']}",
        headers=headers,
        json={"duration_minutes": 45},
    )
    assert updated.status_code == 200
    assert updated.json()["duration_minutes"] == 45
    assert "price" not in updated.json()


def test_team_deletion_protects_pinned_profiles(cms_context) -> None:
    client, context = cms_context
    login = client.post(
        "/api/v1/auth/login",
        json={"email": context["admin_email"], "password": PASSWORD},
    )
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    team_path = "/api/v1/cms/team"
    created = client.post(team_path, headers=headers, json={
        "name": "Temporary profile",
        "title": "Test therapist",
        "description": "Test biography",
        "featured": True,
        "display_order": 0,
    })
    assert created.status_code == 201
    assert created.json()["pinned_order"] is None
    temporary_id = created.json()["id"]

    for path, options in ((team_path, {"headers": headers}), ("/api/v1/site/team", {})):
        people = client.get(path, **options).json()
        assert [person["name"] for person in people[:2]] == ["סיגל לוי", "שיראל לוי"]

    for person in client.get(team_path, headers=headers).json()[:2]:
        path = f"{team_path}/{person['id']}"
        assert client.delete(f"{path}/permanent", headers=headers).status_code == 409
        assert client.delete(path, headers=headers).status_code == 409
        for change in ({"active": False}, {"featured": False}):
            assert client.patch(path, headers=headers, json=change).status_code == 409

    path = f"{team_path}/{temporary_id}"
    assert client.delete(path, headers=headers).json()["active"] is False
    assert client.delete(f"{path}/permanent", headers=headers).status_code == 204
    assert client.patch(path, headers=headers, json={"active": True}).status_code == 404


def test_treatment_and_contact_content_is_public_and_admin_editable(cms_context) -> None:
    client, context = cms_context
    login = client.post(
        "/api/v1/auth/login",
        json={"email": context["admin_email"], "password": PASSWORD},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    values = {
        "treatments_title": "כותרת טיפולים מעודכנת",
        "treatments_description": "תיאור טיפולים מעודכן",
        "contact_phone": "050-1234567",
        "whatsapp_number": "972501234567",
        "business_address": "כתובת לדוגמה",
        "instagram_url": "https://instagram.com/scosmetics",
        "tiktok_url": "https://tiktok.com/@scosmetics",
        "facebook_url": "https://facebook.com/scosmetics",
        "youtube_url": "https://youtube.com/@scosmetics",
    }
    changed = client.patch(
        "/api/v1/cms/content",
        headers=headers,
        json={"values": values},
    )
    assert changed.status_code == 200
    public = client.get("/api/v1/site/content")
    assert public.status_code == 200
    for key, value in values.items():
        assert public.json()[key] == value


def test_hero_video_url_can_be_replaced_and_cleared(cms_context) -> None:
    client, context = cms_context
    login = client.post(
        "/api/v1/auth/login",
        json={"email": context["admin_email"], "password": PASSWORD},
    )
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    field = "hero_video_url"
    cms_path = "/api/v1/cms/content"
    public_path = "/api/v1/site/content"

    saved = client.patch(cms_path, headers=headers, json={
        "values": {field: "https://youtu.be/AbCdEf123_4?si=share"},
    })
    assert saved.status_code == 200
    expected = "https://www.youtube.com/watch?v=AbCdEf123_4"
    assert saved.json()[field] == expected
    assert client.get(public_path).json()[field] == expected

    rejected = client.patch(cms_path, headers=headers, json={
        "values": {field: "https://www.youtube.com/@scosmetics"},
    })
    assert rejected.status_code == 422
    assert client.get(public_path).json()[field] == expected

    cleared = client.patch(cms_path, headers=headers, json={"values": {field: ""}})
    assert cleared.status_code == 200
    assert client.get(public_path).json()[field] == ""
