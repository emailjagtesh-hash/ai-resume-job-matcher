from pydantic import BaseModel,Field
class Resume(BaseModel):
    name:str| None=None
    email:str| None=None
    skills:list[str]=Field(default_factory=list)
    education:list[str]=Field(default_factory=list)
    experience:list[str]=Field(default_factory=list)
    projects:list[str]=Field(default_factory=list)