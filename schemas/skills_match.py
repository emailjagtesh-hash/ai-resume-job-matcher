from pydantic import BaseModel,Field
class SkillsMatch(BaseModel):
    matched_required:list[str]=Field(default_factory=list)
    missing_required:list[str]=Field(default_factory=list)
    matched_preferred:list[str]=Field(default_factory=list)
    missing_preferred:list[str]=Field(default_factory=list)
    