from pydantic import BaseModel, Field


class TreatmentInput(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    category: str = Field(min_length=2, max_length=80)
    description: str = Field(min_length=2)
    duration_minutes: int = Field(gt=0, multiple_of=15)
    accent: str = Field(default="light-pink", max_length=20)
    active: bool = True


class TreatmentPatch(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    category: str | None = Field(default=None, min_length=2, max_length=80)
    description: str | None = Field(default=None, min_length=2)
    duration_minutes: int | None = Field(default=None, gt=0, multiple_of=15)
    accent: str | None = Field(default=None, max_length=20)
    active: bool | None = None


class TreatmentAdminRead(TreatmentInput):
    id: int
