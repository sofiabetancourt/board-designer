"""The shape of a style description (the StyleSpec in PLAN.md)."""

from pydantic import BaseModel, Field


class Colour(BaseModel):
    hex: str = Field(pattern=r"^#[0-9A-Fa-f]{6}$", description="e.g. #FF8DD2")
    weight: float = Field(ge=0, le=1, description="Share of the board, 0 to 1")


class StyleSpec(BaseModel):
    palette: list[Colour] = Field(min_length=3, max_length=8)
    mood_words: list[str] = Field(min_length=3, max_length=8)
    typography: str = Field(description="Typography hints")
    density: str = Field(description="Spacing and density")
    notes: str = Field(description="Decorative details and anything else")
