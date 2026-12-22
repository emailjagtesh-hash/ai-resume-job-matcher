from pydantic import BaseModel, Field
class JobDescription(BaseModel):
    job_title:str
    required_skills:list[str]=Field(default_factory=list)
    preferred_skills:list[str]=Field(default_factory=list)

    experience_required:list[str]=Field(default_factory=list)
    experience_preferred:list[str]=Field(default_factory=list)

    education_required:list[str]=Field(default_factory=list)
    education_preferred:list[str]=Field(default_factory=list)
    responsibilities_required:list[str]=Field(default_factory=list)