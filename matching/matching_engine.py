from schemas.resume import Resume
from schemas.job_description import JobDescription
from schemas.education_match import EducationMatch
from schemas.experience_match import ExperienceMatch
from schemas.skills_match import SkillsMatch
from schemas.candidate_evaluation import CandidateEvaluation
import json
from config import client

def compare_skills(resume:Resume, job:JobDescription)->SkillsMatch:
    resume_skills={s.strip().lower() for s in resume.skills}
    req_skills={s.strip().lower() for s in job.required_skills}
    pref_skills={s.strip().lower() for s in job.preferred_skills}
    matched_required=resume_skills & req_skills
    missing_required=req_skills-resume_skills

    matched_preferred= resume_skills & pref_skills
    missing_preferred= pref_skills - resume_skills
    return SkillsMatch(
        matched_required=sorted(matched_required),
        missing_required=sorted(missing_required),
        matched_preferred=sorted(matched_preferred),
        missing_preferred=sorted(missing_preferred)
    )
def compare_education_llm(resume: Resume, job: JobDescription) -> EducationMatch:
    schema = json.dumps(EducationMatch.model_json_schema())
    prompt = f"""
    Compare the candidate's education with the job requirements.
    Candidate Education: {resume.education}
    Required Education: {job.education_required}
    Preferred Education: {job.education_preferred}
    Return JSON matching based on this schema:{schema}
    Strictly follow the rules stated below:
    Do not classify a requirement as missing merely because it is not
        mentioned in the resume. Use not_stated instead.
    - Only use information explicitly stated in the resume. Never assume qualifications.
    - Put demonstrated requirements in matched_items.
    - Put explicitly unmet requirements in missing_items.
    - Put unverifiable requirements in not_stated.
    - Put ambiguous or potentially equivalent qualifications in needs_review.
    - Evaluate preferred education separately.
    - meets_required = True if all requirements are demonstrated,
    False if at least one is explicitly unmet, and None if information
    is insufficient or ambiguity remains.
    - Briefly explain your conclusions in reasoning.
    """
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0,
    )
    return EducationMatch(**json.loads(response.choices[0].message.content))
def compare_experience_llm(resume:Resume,job:JobDescription)->ExperienceMatch:
    schema=json.dumps(ExperienceMatch.model_json_schema())
    prompt=f"""
    Compare the candidate experience with experience provided by the HR
    Candidate work experience: {resume.experience}
    Required Job Experience:{job.experience_required}
    Preferred Job Experience:{job.experience_preferred}
    Return JSON Matching based on this Schema:{schema}
    Kindly follow these rules for matching:
    - matched_items: Requirements clearly demonstrated by explicit work history, durations, or project outcomes in the resume.
    - missing_items: Requirements explicitly contradicted by the resume (e.g., job requires 3+ years of backend experience, but resume explicitly states only 1 year or only frontend experience).
    - not_stated: Requirements where the resume provides zero evidence or mention either way (omitted topics or missing timeframes that cannot be confirmed or denied).
    - needs_review: Requirements where the resume shows adjacent, transferable, or ambiguous experience that partially overlaps (e.g., academic projects or related tools instead of production experience).
    - Evaluate preferred experience separately into matched_preferred and missing_preferred.
     Do not classify a requirement as missing merely because it is not
    mentioned in the resume. Use not_stated instead.
    - meets_required:
        * True if ALL required items are in matched_items.
        * False if AT LEAST ONE required item is in missing_items.
        * None if there are no missing_items, but at least one requirement is in not_stated or needs_review.
    - Briefly explain your conclusions in reasoning.
    """
    response=client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role":"user","content":prompt}],
        response_format={"type":"json_object"},
        temperature=0,
    )
    return ExperienceMatch(**json.loads(response.choices[0].message.content))
def evaluate_candidate(resume:Resume,job:JobDescription)->CandidateEvaluation:
    skills_result=compare_skills(resume,job)
    education_result=compare_education_llm(resume,job)
    experience_result=compare_experience_llm(resume,job)
    evaluation=CandidateEvaluation(
        candidate_name=resume.name,
        skills=skills_result,
        education=education_result,
        experience=experience_result,
    )
    return evaluation
def score_skills(skills:SkillsMatch)->float | None:
    req_total=len(skills.matched_required)+len(skills.missing_required)
    pref_total=len(skills.matched_preferred)+len(skills.missing_preferred)
    if req_total==0 and pref_total==0:
        return None

    req_ratio=len(skills.matched_required)/req_total if req_total>0 else 1.0
    pref_ratio=len(skills.matched_preferred)/pref_total if pref_total>0 else 1.0
    if req_total > 0 and pref_total>0:
        raw_score=(0.8*req_ratio)+(0.2*pref_ratio)
    elif req_total>0:
        raw_score=req_ratio
    else:
        raw_score=pref_ratio
    return round(raw_score*100,1)

def score_experience(experience:ExperienceMatch)->float |None:
    req_total=len(experience.matched_items)+len(experience.missing_items)
    pref_total=len(experience.matching_preferred)+len(experience.missing_preferred)
    if req_total==0 and pref_total==0:
        return None
    req_ratio=len(experience.matched_items)/req_total if req_total>0 else 1.0
    pref_ratio=len(experience.matching_preferred)/pref_total if pref_total > 0 else 1.0
    if req_total > 0 and pref_total > 0:
        raw_score = (0.8 * req_ratio) + (0.2 * pref_ratio)
    elif req_total > 0:
        raw_score = req_ratio
    else:
        raw_score = pref_ratio

    return round(raw_score * 100, 1)
def score_education(education:EducationMatch)->float|None:
    req_total=len(education.matched_items)+len(education.missing_items)
    pref_total=len(education.matching_preferred)+len(education.missing_preferred)
    if req_total==0 and pref_total==0:
            return None
    req_ratio=len(education.matched_items)/req_total if req_total>0 else 1.0
    pref_ratio=len(education.matching_preferred)/pref_total if pref_total > 0 else 1.0
    if req_total > 0 and pref_total > 0:
            raw_score = (0.8 * req_ratio) + (0.2 * pref_ratio)
    elif req_total > 0:
            raw_score = req_ratio
    else:
            raw_score = pref_ratio
    return round(raw_score * 100, 1)
def calculate_overall_score(skills_score:float|None,experience_score:float|None,education_score:float|None)->float|None:
     weighted_pillars=[
          (skills_score,0.50),
          (experience_score,0.35),
          (education_score,0.15),
     ]
     active_pillars=[(score,weight)for score,weight in weighted_pillars if score is not None]
     if not active_pillars:
          return None
     total_weight=sum(weight for _,weight in active_pillars)
     weighted_sum=sum(score* weight for score,weight in active_pillars)
     return round(weighted_sum / total_weight, 1)
     