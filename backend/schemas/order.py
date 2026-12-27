from pydantic import BaseModel, Field


class Checkout(BaseModel):
    tier: int = Field(strict=True, ge=0, le=3)
