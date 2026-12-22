from schemas.resume import Resume
from schemas.job_description import JobDescription
from matching.matching_engine import evaluate_candidate
from matching.matching_engine import score_experience
from matching.matching_engine import score_skills
from matching.matching_engine import score_education
from matching.matching_engine import calculate_overall_score
from document_parser.document_extractor import extract_text
from parsers.job_parser import extract_job_description
from parsers.resume_parser import extract_resume
resume_text = extract_text("tests/sample_files/sample.pdf")
job_text = extract_text("tests/sample_files/job_description.docx")

candidate = extract_resume(resume_text)
job = extract_job_description(job_text)

evaluation = evaluate_candidate(candidate, job)

skills_score = score_skills(evaluation.skills)
experience_score = score_experience(evaluation.experience)
education_score = score_education(evaluation.education)

overall_score = calculate_overall_score(
    skills_score,
    experience_score,
    education_score
)
print(f"Candidate: {evaluation.candidate_name}")
print("Education:", evaluation.education.model_dump())
print("Experience:", evaluation.experience.model_dump())
print("Skills:", evaluation.skills.model_dump())

print(f"Education Score: {education_score}")
print(f"Experience Score: {experience_score}")
print(f"Skills Score: {skills_score}")
print(f"Overall Match Score: {overall_score}")