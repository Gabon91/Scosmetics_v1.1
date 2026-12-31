from fastapi import APIRouter, Depends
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

