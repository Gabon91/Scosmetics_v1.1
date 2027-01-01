from pydantic import BaseModel, ConfigDict, Field


class TreatmentRead(BaseModel):
    id: int
    name: str
    category: str
    description: str
    duration_minutes: int = Field(gt=0, multiple_of=15)
    accent: str
    image_version: str | None = None
    image_url: str

    model_config = ConfigDict(from_attributes=True)
