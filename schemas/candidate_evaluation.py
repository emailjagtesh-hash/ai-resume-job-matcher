from pydantic import BaseModel, Field
from schemas.education_match import EducationMatch
from schemas.experience_match import ExperienceMatch
from schemas.skills_match import SkillsMatch
class CandidateEvaluation(BaseModel):
    candidate_name:str|None=None
    education:EducationMatch
    experience:ExperienceMatch
    skills:SkillsMatch