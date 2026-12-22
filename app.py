import tempfile
from pathlib import Path
import streamlit as st

from document_parser.document_extractor import extract_text
from parsers.resume_parser import extract_resume
from parsers.job_parser import extract_job_description
from matching.matching_engine import(
    evaluate_candidate,
    score_skills,
    score_experience,
    score_education,
    calculate_overall_score,
)
st.set_page_config(page_title="AI Resume and Job Matcher",page_icon="📄", layout="wide")
st.title("AI Resume and Job Description Matcher")
st.markdown("Upload a candidate resume and paste a job description to run structured extraction and hybrid match scoring.")
col1,col2=st.columns(2)
with col1:
    uploaded_resume=st.file_uploader(
        "Upload Candidate Resume (.pdf, .docx, .txt)",
        type=["pdf", "docx", "txt"],
    )
with col2:
    job_text=st.text_area(
        "Paste Job Description",
        height=220,
        placeholder="Paste the full job posting (requirements, skills, education, responsibilities)...",
    )
if st.button("Evaluate Candidate", type="primary", use_container_width=True):
    if not uploaded_resume:
        st.warning("Please upload a resume file first.")
    elif not job_text.strip():
        st.warning("Please paste a job description.")
    else:
        with st.spinner("Extracting schemas and evaluating match..."):
            # Save uploaded file temporarily so extract_text() can read it via Path
            suffix = Path(uploaded_resume.name).suffix
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
                tmp_file.write(uploaded_resume.getvalue())
                tmp_path = tmp_file.name

            try:
                resume_text = extract_text(tmp_path)
                candidate = extract_resume(resume_text)
                job = extract_job_description(job_text)

                evaluation = evaluate_candidate(candidate, job)

                skills_score = score_skills(evaluation.skills)
                experience_score = score_experience(evaluation.experience)
                education_score = score_education(evaluation.education)
                overall_score = calculate_overall_score(
                    skills_score, experience_score, education_score
                )
            finally:
                Path(tmp_path).unlink(missing_ok=True)

        # --- Results Dashboard ---
        st.divider()
        st.subheader(f"Results for {evaluation.candidate_name or 'Candidate'} — {job.job_title}")

        # Top KPI Metrics
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Overall Match", f"{overall_score}%" if overall_score is not None else "N/A")
        m2.metric("Skills Score", f"{skills_score}%" if skills_score is not None else "N/A")
        m3.metric("Experience Score", f"{experience_score}%" if experience_score is not None else "N/A")
        m4.metric("Education Score", f"{education_score}%" if education_score is not None else "N/A")

        # Human Review Alert Banner
        if evaluation.requires_human_review or evaluation.review_flags:
            st.warning(
                "**Human Review Recommended:** "
                + (", ".join(evaluation.review_flags) if evaluation.review_flags else "Ambiguous or unstated requirements detected.")
            )

        # Detailed Breakdown Tabs
        tab1, tab2, tab3, tab4 = st.tabs(["Skills Breakdown", "Experience", "Education", "Raw JSON"])

        with tab1:
            s_col1, s_col2 = st.columns(2)
            with s_col1:
                st.markdown("**Matched Required Skills**")
                st.write(evaluation.skills.matched_required or "None")
                st.markdown("**Matched Preferred Skills**")
                st.write(evaluation.skills.matched_preferred or "None")
            with s_col2:
                st.markdown("**Missing Required Skills**")
                st.write(evaluation.skills.missing_required or "None")
                st.markdown("**Missing Preferred Skills**")
                st.write(evaluation.skills.missing_preferred or "None")

        with tab2:
            st.markdown(f"**Meets Required Experience:** `{evaluation.experience.meets_required}`")
            st.info(evaluation.experience.reasoning)
            st.write("**Demonstrated:**", evaluation.experience.matched_items)
            st.write("**Missing:**", evaluation.experience.missing_items)
            st.write("**Not Stated:**", evaluation.experience.not_stated)

        with tab3:
            st.markdown(f"**Meets Required Education:** `{evaluation.education.meets_required}`")
            st.info(evaluation.education.reasoning)
            st.write("**Matched:**", evaluation.education.matched_items)
            st.write("**Needs Review:**", evaluation.education.needs_review)

        with tab4:
            st.json(evaluation.model_dump())