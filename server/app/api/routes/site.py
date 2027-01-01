from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Path, Response
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.dependencies.auth import DatabaseSession
from app.db.seed import TREATMENT_CATALOG_INITIALIZED
from app.models.site import Equipment, SiteContent, TeamMember
from app.schemas.site import EquipmentRead, TeamMemberRead

router = APIRouter()


def equipment_read(item: Equipment) -> EquipmentRead:
    return EquipmentRead(
        id=item.id, name=item.name, manufacturer=item.manufacturer,
        description=item.description, image_url=item.image_url,
        image_version=item.image_version,
        treatment_ids=[treatment.id for treatment in item.treatments], active=item.active,
    )


@router.get("/content", response_model=dict[str, str])
def public_content(session: DatabaseSession) -> dict[str, str]:
    items = session.scalars(select(SiteContent).where(SiteContent.key != TREATMENT_CATALOG_INITIALIZED))
    return {item.key: item.value for item in items}


@router.get("/equipment", response_model=list[EquipmentRead])
def public_equipment(session: DatabaseSession) -> list[EquipmentRead]:
    items = session.scalars(
        select(Equipment).where(Equipment.active.is_(True))
        .options(selectinload(Equipment.treatments)).order_by(Equipment.id)
    ).all()
    return [equipment_read(item) for item in items]


@router.get("/team", response_model=list[TeamMemberRead])
def public_team(session: DatabaseSession) -> list[TeamMemberRead]:
    people = session.scalars(
        select(TeamMember).where(TeamMember.active.is_(True))
        .order_by(TeamMember.pinned_order.is_(None), TeamMember.pinned_order, TeamMember.display_order, TeamMember.id)
    ).all()
    return [TeamMemberRead.model_validate(person) for person in people]


@router.get(
    "/images/{collection}/{item_id}/{version}",
    response_class=Response,
    responses={200: {"content": {"image/webp": {}}}},
)
def site_image(
    collection: Literal["equipment", "team"],
    item_id: int,
    version: Annotated[str, Path(pattern=r"^[0-9a-f]{32}$")],
    session: DatabaseSession,
) -> Response:
    model = Equipment if collection == "equipment" else TeamMember
    image = session.scalar(select(model.image_data).where(
        model.id == item_id,
        model.active.is_(True),
        model.image_version == version,
    ))
    if image is None:
        raise HTTPException(404, "Site image not found")
    return Response(
        image, media_type="image/webp",
        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
    )
