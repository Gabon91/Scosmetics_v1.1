from pydantic import BaseModel, Field

from app.services.image_uploads import MAX_ENCODED_IMAGE_LENGTH


class TreatmentInput(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    category: str = Field(min_length=2, max_length=80)
    description: str = Field(min_length=2)
    duration_minutes: int = Field(gt=0, multiple_of=15)
    accent: str = Field(default="light-pink", max_length=20)
    active: bool = True


class TreatmentCreate(TreatmentInput):
    image_base64: str | None = Field(default=None, min_length=1, max_length=MAX_ENCODED_IMAGE_LENGTH)


class TreatmentPatch(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    category: str | None = Field(default=None, min_length=2, max_length=80)
    description: str | None = Field(default=None, min_length=2)
    duration_minutes: int | None = Field(default=None, gt=0, multiple_of=15)
    accent: str | None = Field(default=None, max_length=20)
    active: bool | None = None
    image_base64: str | None = Field(default=None, min_length=1, max_length=MAX_ENCODED_IMAGE_LENGTH)


class TreatmentAdminRead(TreatmentInput):
    id: int
    image_version: str | None = None
    image_url: str
