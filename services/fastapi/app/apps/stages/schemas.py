from pydantic import BaseModel


class StageResponse(BaseModel):
    id: int
    name: str
    description: str | None
