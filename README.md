An end-to-end structured AI evaluation pipeline that parses candidate resumes (.pdf, .docx, .txt) and job postings into validated Pydantic schemas, then evaluates candidate fit using a hybrid deterministic + LLM scoring engine.
 Live Demo: Launch Streamlit App https://ai-resume-job-matcher-9qxrvpukjfsrddnfr3nz6e.streamlit.app/
 • Multi-Format Document Ingestion: Extracts clean text from .pdf (pypdf), .docx (python-docx), and .txt files.
• Strict Schema Extraction: Uses Pydantic models (Resume, JobDescription, CandidateEvaluation) to enforce type-safe JSON outputs from Groq-hosted LLMs and prevent schema drift.
• Hybrid Evaluation Architecture:
	• Skills Matching (Deterministic): Uses normalized Python set operations to compute exact matched/missing required and preferred skills at zero latency or token cost.
	• Education & Experience Matching (Semantic LLM): Evaluates degree equivalencies, related majors, and project/work experience using explicit evidence rules (matched_items, missing_items, not_stated, needs_review).
• Dynamic Weighted Scoring: Computes an overall fit score (50% Skills, 35% Experience, 15% Education) with automatic weight re-normalization when a job posting omits a category.
• Hallucination Guardrails & Human-Review Flags: Automatically flags unstated requirements or borderline qualifications (requires_human_review) for recruiter verification.
• Interactive Web Dashboard: Built with Streamlit to upload resumes, paste job descriptions, inspect pillar breakdowns, and export full JSON reports.
Project Architecture
ai-resume-job-matcher/
├── app.py                        # Streamlit web application & dashboard UI
├── main.py                       # CLI entry point for batch/local pipeline testing
├── config.py                     # Groq API client configuration (.env & Streamlit Secrets)
├── requirements.txt              # Project dependencies
├── .env.example                  # Environment variable template
├── document_parser/
│   └── document_extractor.py     # Multi-format file loader (.pdf, .docx, .txt)
├── schemas/
│   ├── resume.py                 # Candidate resume Pydantic schema
│   ├── job_description.py        # Job posting Pydantic schema
│   ├── education_match.py        # Education evaluation schema
│   ├── experience_match.py       # Experience evaluation schema
│   └── candidate_evaluation.py   # Unified evaluation & scoring report schema
├── parsers/
│   ├── resume_parser.py          # LLM-powered resume text-to-JSON extractor
│   └── job_parser.py             # LLM-powered job description extractor
└── matching/
    └── matching_engine.py        # Hybrid matching, pillar scoring, and weighted aggregation
Clone the Repository
git clone https://github.com
cd ai-resume-job-matcher
Set Up a Virtual Environment & Install Dependencies
python -m venv venv

# On Windows (PowerShell):
.\venv\Scripts\Activate

# On macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
Copy .env.example to .env and add your API key from the Groq Console:
cp .env.example .env
Inside .env
Launch the Streamlit App
streamlit run app.py

Tech Stack

• Language: Python 3.10+
• Data Validation & Schemas: Pydantic v2
• LLM Inference: Groq API (openai/gpt-oss-120b with structured JSON mode)
• Document Parsing: pypdf, python-docx
• Frontend UI: Streamlit