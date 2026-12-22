from pydantic import BaseModel, Field
class EducationMatch(BaseModel):
    meets_required: bool| None=None
    matched_items: list[str] = Field(default_factory=list)
    missing_items: list[str] = Field(default_factory=list)
    not_stated:list[str]=Field(default_factory=list)

    needs_review: list[str] = Field(default_factory=list, description="Degrees that are close or related majors needing human review")
    matching_preferred:list[str]=Field(default_factory=list)
    missing_preferred:list[str]=Field(default_factory=list)
    not_stated_preferred: list[str] = Field(default_factory=list)
    reasoning: str