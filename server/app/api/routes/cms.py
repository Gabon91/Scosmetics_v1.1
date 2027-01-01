import re
from typing import Annotated
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from app.api.dependencies.auth import DatabaseSession, require_roles
from app.api.routes.site import equipment_read
from app.db.seed import DEFAULT_SITE_CONTENT, TREATMENT_CATALOG_INITIALIZED
from app.models.image_upload import StoredImage
from app.models.site import Equipment, SiteContent, TeamMember
from app.models.treatment import Treatment
from app.models.user import User, UserRole
from app.schemas.cms import TreatmentAdminRead, TreatmentCreate, TreatmentPatch
from app.schemas.site import (
    ContentUpdate,
    EquipmentCreate,
    EquipmentPatch,
    EquipmentRead,
    TeamMemberCreate,
    TeamMemberPatch,
    TeamMemberRead,
)
from app.services.image_uploads import normalize_image_upload

router = APIRouter()
Administrator = Annotated[User, Depends(require_roles(UserRole.ADMIN))]


def treatment_read(item: Treatment) -> TreatmentAdminRead:
    return TreatmentAdminRead(
        id=item.id,
        name=item.name,
        category=item.category,
        description=item.description,
        duration_minutes=item.duration_minutes,
        accent=item.accent,
        active=item.active,
        image_version=item.image_version,
        image_url=item.image_url,
    )


def set_uploaded_image(item: StoredImage, encoded: str | None) -> None:
    if encoded is None:
        return
    try:
        item.image_data = normalize_image_upload(encoded)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    item.image_version = uuid4().hex


def apply_fields(
    item: Treatment | Equipment | TeamMember,
    data: BaseModel,
    skip: set[str] = frozenset(),
) -> None:
    for key, value in data.model_dump(exclude_unset=True, exclude_none=True).items():
        if key not in skip:
            setattr(item, key, value)


def resolve_treatments(session: DatabaseSession, ids: list[int]) -> list[Treatment]:
    unique_ids = set(ids)
    treatments = list(
        session.scalars(
            select(Treatment).where(
                Treatment.id.in_(unique_ids),
                Treatment.active.is_(True),
            )
        )
    )
    if len(treatments) != len(unique_ids):
        raise HTTPException(422, "Every related treatment must be active and exist")
    return treatments


@router.get("/treatments", response_model=list[TreatmentAdminRead])
def all_treatments(_: Administrator, session: DatabaseSession) -> list[TreatmentAdminRead]:
    return [treatment_read(item) for item in session.scalars(select(Treatment).order_by(Treatment.id))]


@router.post("/treatments", response_model=TreatmentAdminRead, status_code=status.HTTP_201_CREATED)
def create_treatment(
    data: TreatmentCreate,
    _: Administrator,
    session: DatabaseSession,
) -> TreatmentAdminRead:
    item = Treatment(**data.model_dump(exclude={"image_base64"}))
    set_uploaded_image(item, data.image_base64)
    session.add(item)
    session.commit()
    return treatment_read(item)


@router.patch("/treatments/{treatment_id}", response_model=TreatmentAdminRead)
def update_treatment(
    treatment_id: int,
    data: TreatmentPatch,
    _: Administrator,
    session: DatabaseSession,
) -> TreatmentAdminRead:
    item = session.get(Treatment, treatment_id)
    if item is None:
        raise HTTPException(404, "Treatment not found")
    set_uploaded_image(item, data.image_base64)
    apply_fields(item, data, {"image_base64"})
    session.commit()
    return treatment_read(item)


@router.delete("/treatments/{treatment_id}", response_model=TreatmentAdminRead)
def archive_treatment(
    treatment_id: int,
    _: Administrator,
    session: DatabaseSession,
) -> TreatmentAdminRead:
    item = session.get(Treatment, treatment_id)
    if item is None:
        raise HTTPException(404, "Treatment not found")
    item.active = False
    session.commit()
    return treatment_read(item)


@router.delete(
    "/treatments/{treatment_id}/permanent",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Permanently delete a treatment",
)
def delete_treatment(
    treatment_id: int, _: Administrator, session: DatabaseSession
) -> None:
    item = session.get(Treatment, treatment_id)
    if item is None:
        raise HTTPException(404, "Treatment not found")
    session.delete(item)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(
            409, "הטיפול מקושר לנתוני עבר ולכן אי אפשר למחוק אותו. אפשר להסתיר אותו מהאתר."
        ) from exc


@router.get("/content", response_model=dict[str, str])
def all_content(_: Administrator, session: DatabaseSession) -> dict[str, str]:
    items = session.scalars(select(SiteContent).where(SiteContent.key != TREATMENT_CATALOG_INITIALIZED))
    return {item.key: item.value for item in items}


def normalize_hero_video_url(value: str) -> str:
    value = value.strip()
    if not value:
        return ""

    error = HTTPException(422, "יש להזין קישור לסרטון YouTube.")
    try:
        url = urlsplit(value)
        host = url.hostname
    except ValueError as exc:
        raise error from exc

    if url.scheme not in {"http", "https"}:
        raise error

    path = url.path.strip("/").split("/")
    video_id = ""
    if host in {"youtu.be", "www.youtu.be"} and len(path) == 1:
        video_id = path[0]
    elif host in {"youtube.com", "www.youtube.com", "m.youtube.com"}:
        if path == ["watch"]:
            video_id = parse_qs(url.query).get("v", [""])[0]
        elif len(path) == 2 and path[0] in {"shorts", "live", "embed"}:
            video_id = path[1]
    elif host in {"youtube-nocookie.com", "www.youtube-nocookie.com"}:
        if len(path) == 2 and path[0] == "embed":
            video_id = path[1]

    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise error
    return f"https://www.youtube.com/watch?v={video_id}"


@router.patch("/content", response_model=dict[str, str])
def update_content(
    data: ContentUpdate,
    _: Administrator,
    session: DatabaseSession,
) -> dict[str, str]:
    if not data.values.keys() <= DEFAULT_SITE_CONTENT.keys():
        raise HTTPException(422, "Unknown site content key")
    if any(len(value) > 4000 for value in data.values.values()):
        raise HTTPException(422, "Site content value is too long")
    values = dict(data.values)
    if "hero_video_url" in values:
        values["hero_video_url"] = normalize_hero_video_url(values["hero_video_url"])
    for key, value in values.items():
        item = session.get(SiteContent, key)
        if item is None:
            session.add(SiteContent(key=key, value=value))
        else:
            item.value = value
    session.commit()
    return all_content(_, session)


@router.get("/equipment", response_model=list[EquipmentRead])
def all_equipment(_: Administrator, session: DatabaseSession) -> list[EquipmentRead]:
    items = session.scalars(
        select(Equipment)
        .options(selectinload(Equipment.treatments))
        .order_by(Equipment.id)
    ).all()
    return [equipment_read(item) for item in items]


@router.post("/equipment", response_model=EquipmentRead, status_code=status.HTTP_201_CREATED)
def create_equipment(
    data: EquipmentCreate,
    _: Administrator,
    session: DatabaseSession,
) -> EquipmentRead:
    treatments = resolve_treatments(session, data.treatment_ids)
    item = Equipment(
        **data.model_dump(exclude={"treatment_ids", "image_base64"}),
        treatments=treatments,
    )
    set_uploaded_image(item, data.image_base64)
    session.add(item)
    session.commit()
    return equipment_read(item)


@router.patch("/equipment/{equipment_id}", response_model=EquipmentRead)
def update_equipment(
    equipment_id: int,
    data: EquipmentPatch,
    _: Administrator,
    session: DatabaseSession,
) -> EquipmentRead:
    item = session.scalar(
        select(Equipment)
        .where(Equipment.id == equipment_id)
        .options(selectinload(Equipment.treatments))
    )
    if item is None:
        raise HTTPException(404, "Equipment not found")
    if data.treatment_ids is not None:
        item.treatments = resolve_treatments(session, data.treatment_ids)
    set_uploaded_image(item, data.image_base64)
    apply_fields(item, data, {"treatment_ids", "image_base64"})
    session.commit()
    return equipment_read(item)


@router.delete("/equipment/{equipment_id}", response_model=EquipmentRead)
def archive_equipment(
    equipment_id: int,
    _: Administrator,
    session: DatabaseSession,
) -> EquipmentRead:
    item = session.scalar(
        select(Equipment)
        .where(Equipment.id == equipment_id)
        .options(selectinload(Equipment.treatments))
    )
    if item is None:
        raise HTTPException(404, "Equipment not found")
    item.active = False
    session.commit()
    return equipment_read(item)


@router.get("/team", response_model=list[TeamMemberRead])
def all_team(_: Administrator, session: DatabaseSession) -> list[TeamMemberRead]:
    people = session.scalars(
        select(TeamMember).order_by(
            TeamMember.pinned_order.is_(None), TeamMember.pinned_order, TeamMember.display_order, TeamMember.id
        )
    ).all()
    return [TeamMemberRead.model_validate(person) for person in people]


@router.post("/team", response_model=TeamMemberRead, status_code=status.HTTP_201_CREATED)
def create_team_member(
    data: TeamMemberCreate,
    _: Administrator,
    session: DatabaseSession,
) -> TeamMemberRead:
    item = TeamMember(**data.model_dump(exclude={"image_base64"}))
    set_uploaded_image(item, data.image_base64)
    session.add(item)
    session.commit()
    return TeamMemberRead.model_validate(item)


@router.patch("/team/{member_id}", response_model=TeamMemberRead)
def update_team_member(
    member_id: int,
    data: TeamMemberPatch,
    _: Administrator,
    session: DatabaseSession,
) -> TeamMemberRead:
    item = session.get(TeamMember, member_id)
    if item is None:
        raise HTTPException(404, "Team member not found")
    if item.pinned_order is not None and (data.active is False or data.featured is False):
        raise HTTPException(409, "הפרופיל הזה קבוע בראש אזור הצוות.")
    set_uploaded_image(item, data.image_base64)
    apply_fields(item, data, {"image_base64"})
    session.commit()
    return TeamMemberRead.model_validate(item)


@router.delete("/team/{member_id}", response_model=TeamMemberRead)
def archive_team_member(
    member_id: int,
    _: Administrator,
    session: DatabaseSession,
) -> TeamMemberRead:
    item = session.get(TeamMember, member_id)
    if item is None:
        raise HTTPException(404, "Team member not found")
    if item.pinned_order is not None:
        raise HTTPException(409, "אי אפשר להסתיר פרופיל קבוע.")
    item.active = False
    session.commit()
    return TeamMemberRead.model_validate(item)


@router.delete(
    "/team/{member_id}/permanent",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Permanently delete a team card",
)
def delete_team_member(
    member_id: int,
    _: Administrator,
    session: DatabaseSession,
) -> None:
    item = session.get(TeamMember, member_id)
    if item is None:
        raise HTTPException(404, "Team member not found")
    if item.pinned_order is not None:
        raise HTTPException(409, "אי אפשר למחוק פרופיל קבוע.")
    session.delete(item)
    session.commit()
