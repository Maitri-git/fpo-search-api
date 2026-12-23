
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class FPOResponse(BaseModel):
    id: int
    name: str
    registration_number: str
    state: str
    district: str
    village: str
    primary_crop: str
    member_count: int
    description: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FPOListResponse(BaseModel):
    total: int
    limit: int
    next_cursor: str | None
    items: list[FPOResponse]
