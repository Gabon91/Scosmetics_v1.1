from fastapi import APIRouter, Depends, HTTPException, Path, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.treatment import TreatmentRead
from app.models.treatment import Treatment

router = APIRouter()


@router.get("", response_model=list[TreatmentRead], summary="List active treatments")
def list_treatments(
    session: Session = Depends(get_db),
) -> list[TreatmentRead]:
    treatments = session.scalars(
        select(Treatment).where(Treatment.active.is_(True)).order_by(Treatment.id)
    )
    return [TreatmentRead.model_validate(treatment) for treatment in treatments]


@router.get(
    "/{treatment_id}/image/{version}",
    response_class=Response,
    responses={200: {"content": {"image/webp": {}}}},
)
def treatment_image(
    treatment_id: int,
    version: str = Path(pattern=r"^[0-9a-f]{32}$"),
    session: Session = Depends(get_db),
) -> Response:
    image = session.scalar(
        select(Treatment.image_data).where(
            Treatment.id == treatment_id,
            Treatment.image_version == version,
            Treatment.active.is_(True),
        )
    )
    if image is None:
        raise HTTPException(404, "Treatment image not found")
    return Response(
        image, media_type="image/webp",
        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
    )

