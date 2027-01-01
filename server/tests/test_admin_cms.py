from base64 import b64encode
from datetime import date
from io import BytesIO
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine, delete, select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.core.tokens import issue_token_pair
from app.db.seed import DEFAULT_SITE_CONTENT, seed_site_content, seed_treatments
from app.db.session import SessionLocal
from app.main import app
from app.models.site import SiteContent
from app.models.treatment import Treatment
from app.models.user import User, UserRole
from app.models.waitlist import WaitlistEntry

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


def test_admin_can_change_only_own_password_and_old_tokens_expire(cms_context) -> None:
    client, context = cms_context
    email = context["admin_email"]
    new_password = "Ab1!xyZ9"
    login_path = "/api/v1/auth/login"
    password_path = "/api/v1/auth/password"
    tokens = client.post(login_path, json={"email": email, "password": PASSWORD}).json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}
    data = {
        "current_password": PASSWORD,
        "new_password": new_password,
        "confirm_password": new_password,
    }

    assert client.post(password_path, json=data).status_code == 401
    customer_headers = {"Authorization": f"Bearer {context['customer_token']}"}
    assert client.post(password_path, headers=customer_headers, json=data).status_code == 403
    invalid = client.post(password_path, headers=headers, json={**data, "new_password": "Aa1!xyz"})
    assert invalid.status_code == 422
    assert all(secret not in invalid.text for secret in (PASSWORD, new_password, "Aa1!xyz"))
    assert client.post(password_path, headers=headers, json={
        **data, "confirm_password": "Another long test passphrase",
    }).status_code == 422
    assert client.post(password_path, headers=headers, json={
        **data, "current_password": "wrong password",
    }).status_code == 400
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 200

    assert client.post(password_path, headers=headers, json={
        **data, "email": context["customer_email"],
    }).status_code == 204
    with SessionLocal() as session:
        customer = session.get(User, context["customer_id"])
        assert customer.session_version is None
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 401
    assert client.post("/api/v1/auth/refresh", json={
        "refresh_token": tokens["refresh_token"],
    }).status_code == 401
    assert client.post(login_path, json={"email": email, "password": PASSWORD}).status_code == 401
    new_login = client.post(login_path, json={"email": email, "password": new_password})
    assert new_login.status_code == 200
    account = client.get("/api/v1/auth/me", headers={
        "Authorization": f"Bearer {new_login.json()['access_token']}",
    })
    assert account.status_code == 200
    assert account.json()["email"] == email


def test_password_change_requires_every_character_category(cms_context) -> None:
    client, context = cms_context
    token = client.post("/api/v1/auth/login", json={
        "email": context["admin_email"], "password": PASSWORD,
    }).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    for weak_password in ("abcd123!", "ABCD123!", "AbCdxyz!", "Abcd1234", "Abcd123 "):
        response = client.post("/api/v1/auth/password", headers=headers, json={
            "current_password": PASSWORD,
            "new_password": weak_password,
            "confirm_password": weak_password,
        })
        assert response.status_code == 422
        assert weak_password not in response.text
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 200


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


def test_treatment_image_can_be_uploaded_replaced_hidden_and_deleted(cms_context) -> None:
    client, context = cms_context
    token = issue_token_pair(context["admin_id"], UserRole.ADMIN).access_token
    headers = {"Authorization": f"Bearer {token}"}
    cms_path = "/api/v1/cms/treatments"
    public_path = "/api/v1/treatments"

    def png(color: str) -> str:
        with Image.new("RGB", (20, 10), color) as image, BytesIO() as output:
            image.save(output, "PNG")
            return b64encode(output.getvalue()).decode("ascii")

    data = {
        "name": "Treatment with an image", "category": "Test category",
        "description": "Test description", "duration_minutes": 30,
        "image_base64": png("red"),
    }
    assert client.post(cms_path, json=data).status_code == 401
    created = client.post(cms_path, headers=headers, json=data)
    assert created.status_code == 201
    treatment_id = created.json()["id"]
    version = created.json()["image_version"]
    image_path = f"{public_path}/{treatment_id}/image/{version}"
    image = client.get(image_path)
    assert image.status_code == 200
    assert image.headers["content-type"] == "image/webp"
    assert image.headers["x-content-type-options"] == "nosniff"
    with Image.open(BytesIO(image.content)) as stored:
        assert stored.size == (20, 10)
    public_record = next(item for item in client.get(public_path).json() if item["id"] == treatment_id)
    assert public_record["image_version"] == version
    assert "image_data" not in public_record

    treatment_path = f"{cms_path}/{treatment_id}"
    rejected = client.patch(treatment_path, headers=headers, json={
        "image_base64": b64encode(b"<svg/>").decode("ascii"), "name": "Do not save",
    })
    assert rejected.status_code == 422
    assert client.get(image_path).content == image.content
    assert next(item for item in client.get(cms_path, headers=headers).json()
                if item["id"] == treatment_id)["name"] == data["name"]

    replaced = client.patch(treatment_path, headers=headers, json={"image_base64": png("blue")})
    assert replaced.status_code == 200
    updated_path = f"{public_path}/{treatment_id}/image/{replaced.json()['image_version']}"
    assert client.get(image_path).status_code == 404
    assert client.get(updated_path).content != image.content
    assert client.patch(treatment_path, headers=headers, json={"active": False}).status_code == 200
    assert client.get(updated_path).status_code == 404
    assert client.patch(treatment_path, headers=headers, json={"active": True}).status_code == 200
    assert client.get(updated_path).status_code == 200
    assert client.delete(f"{treatment_path}/permanent").status_code == 401
    assert client.delete(f"{treatment_path}/permanent", headers=headers).status_code == 204
    assert client.get(updated_path).status_code == 404
    assert all(item["id"] != treatment_id for item in client.get(cms_path, headers=headers).json())


def test_deleting_treatment_linked_to_history_allows_hiding(cms_context) -> None:
    client, context = cms_context
    token = issue_token_pair(context["admin_id"], UserRole.ADMIN).access_token
    headers = {"Authorization": f"Bearer {token}"}
    created = client.post("/api/v1/cms/treatments", headers=headers, json={
        "name": "Historical treatment", "category": "Test category",
        "description": "Test description", "duration_minutes": 30,
    })
    assert created.status_code == 201
    treatment_id = created.json()["id"]
    path = f"/api/v1/cms/treatments/{treatment_id}"
    with SessionLocal() as session:
        session.add(WaitlistEntry(
            user_id=context["customer_id"], treatment_id=treatment_id, preferred_date=date(2026, 1, 1)
        ))
        session.commit()
    try:
        assert client.delete(f"{path}/permanent", headers=headers).status_code == 409
        assert client.patch(path, headers=headers, json={"active": False}).json()["active"] is False
    finally:
        with SessionLocal() as session:
            session.execute(delete(WaitlistEntry).where(WaitlistEntry.treatment_id == treatment_id))
            session.commit()
        assert client.delete(f"{path}/permanent", headers=headers).status_code == 204


def test_site_defaults_fill_only_missing_cms_fields() -> None:
    engine = create_engine("sqlite://")
    try:
        SiteContent.__table__.create(engine)
        with Session(engine) as session:
            session.add_all([
                SiteContent(key="about_title", value="כותרת שנערכה ב־CMS"),
                SiteContent(key="contact_phone", value=""),
                SiteContent(key="hero_video_url", value=""),
            ])
            session.commit()
            seed_site_content(session)
            seed_site_content(session)
            stored = dict(session.execute(select(SiteContent.key, SiteContent.value)).all())
            assert stored == {
                **DEFAULT_SITE_CONTENT,
                "about_title": "כותרת שנערכה ב־CMS",
                "contact_phone": "",
                "hero_video_url": "",
            }
    finally:
        engine.dispose()


def test_empty_treatment_catalog_stays_empty_after_initialization() -> None:
    engine = create_engine("sqlite://")
    try:
        SiteContent.__table__.create(engine)
        Treatment.__table__.create(engine)
        with Session(engine) as session:
            seed_treatments(session)
            assert session.scalar(select(Treatment.id).limit(1)) is not None
            session.execute(delete(Treatment))
            session.commit()
            seed_treatments(session)
            assert session.scalar(select(Treatment.id).limit(1)) is None
    finally:
        engine.dispose()


@pytest.mark.parametrize(("collection", "details"), [
    ("equipment", {"manufacturer": "Test manufacturer"}),
    ("team", {"title": "Test therapist"}),
])
def test_site_cards_keep_legacy_images_and_can_replace_uploads(cms_context, collection, details) -> None:
    client, context = cms_context
    token = issue_token_pair(context["admin_id"], UserRole.ADMIN).access_token
    headers = {"Authorization": f"Bearer {token}"}
    cms_path = f"/api/v1/cms/{collection}"

    def png(color: str) -> str:
        with Image.new("RGB", (20, 10), color) as image, BytesIO() as output:
            image.save(output, "PNG")
            return b64encode(output.getvalue()).decode("ascii")

    created = client.post(cms_path, headers=headers, json={
        **details, "name": f"Test {collection}", "description": "Test card description",
        "image_url": "/images/legacy.png",
    })
    assert created.status_code == 201
    legacy = created.json()
    item_id = legacy["id"]
    assert legacy["image_version"] is None
    assert legacy["image_url"] == "/images/legacy.png"
    item_path = f"{cms_path}/{item_id}"

    uploaded = client.patch(item_path, headers=headers, json={"image_base64": png("red")})
    assert uploaded.status_code == 200
    version = uploaded.json()["image_version"]
    public_card = next(item for item in client.get(f"/api/v1/site/{collection}").json()
                       if item["id"] == item_id)
    assert public_card["image_version"] == version
    image_path = f"/api/v1/site/images/{collection}/{item_id}/{version}"
    original = client.get(image_path)
    assert original.status_code == 200
    assert original.headers["content-type"] == "image/webp"

    rejected = client.patch(item_path, headers=headers, json={"image_base64": "invalid"})
    assert rejected.status_code == 422
    assert client.get(image_path).content == original.content

    updated = client.patch(item_path, headers=headers, json={"image_base64": png("blue")})
    assert updated.status_code == 200
    replacement = updated.json()["image_version"]
    assert replacement != version
    assert client.get(image_path).status_code == 404
    replacement_path = f"/api/v1/site/images/{collection}/{item_id}/{replacement}"
    assert client.get(replacement_path).content != original.content
    assert client.patch(item_path, headers=headers, json={"active": False}).status_code == 200
    assert client.get(replacement_path).status_code == 404

    new = client.post(cms_path, headers=headers, json={
        **details, "name": f"New {collection}", "description": "An uploaded image",
        "image_base64": png("purple"),
    })
    assert new.status_code == 201
    new_card = new.json()
    new_image = f"/api/v1/site/images/{collection}/{new_card['id']}/{new_card['image_version']}"
    assert client.get(new_image).status_code == 200
    assert client.patch(f"{cms_path}/{new_card['id']}", headers=headers, json={"active": False}).status_code == 200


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
