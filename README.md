# AI Recruitment & Talent Assessment System

A Streamlit application that uses CrewAI and Google's Gemini model to analyze a job description and multiple candidate resumes (PDF/DOCX), then prepare an evidence-based recruitment assessment report for human review.

**Live App:** [AI Recruitment & Talent Assessment System](https://airecruitment-talentassessmentsystem-vmegfs8nzaqpenn94nyth9.streamlit.app/)

## Features
- Upload one job description in PDF or DOCX format.
- Upload one or more candidate resumes in PDF or DOCX format.
- Run an eight-agent, eight-task sequential CrewAI workflow.
- Review and download the generated recruitment report.
- Treat missing resume evidence as unknown rather than proof that a candidate lacks a skill.
- Keep the final hiring decision with the human recruiter.

## Project structure

```text
AI_Recruitment_Streamlit_Deploy/
├── app.py
├── requirements.txt
├── README.md
├── config.py
├── document_reader.py
├── agents.py
├── tasks.py
└── recruitment.py
```

## Run locally

1. Install Python 3.11 or 3.12.
2. Create and activate a virtual environment.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Set your Gemini API key as an environment variable (do not commit it):

   ```bash
   export GEMINI_API_KEY="YOUR_API_KEY"
   ```

   On Windows PowerShell:

   ```powershell
   $env:GEMINI_API_KEY="YOUR_API_KEY"
   ```

5. Start Streamlit:

   ```bash
   streamlit run app.py
   ```

## Deploy on Streamlit Community Cloud

1. Upload the contents of this folder to the root of a GitHub repository. `app.py` must be at the repository root.
2. In Streamlit Community Cloud, create an app and select that repository, branch, and `app.py` as the entrypoint.
3. Open the app's **Settings → Secrets** and add:

   ```toml
   GEMINI_API_KEY = "YOUR_ACTUAL_GEMINI_API_KEY"
   ```

4. Save and deploy.

Never upload your API key, candidate resumes, personal candidate data, generated assessment records, or `.streamlit/secrets.toml` to a public GitHub repository. Use a private repository where appropriate.

## Important notes
- The redesigned workspace processes PDF/DOCX files temporarily, supports up to 12 resumes (10 MB each), and stores only the review brief in the current Streamlit session. Scanned or encrypted PDFs require an accessible text version.
- Only send documents that you are authorized to process with Gemini. Remove sensitive and unrelated personal information. Candidate document identifiers are unique; missing evidence is not evidence of a missing skill.
- Streamlit Community Cloud local files should not be treated as permanent storage.
- Anyone who can access an unrestricted public app may be able to submit documents and consume your Gemini API quota. Add suitable access controls before sharing it widely.
- The report is decision support only. A human recruiter must verify the evidence and make all hiring decisions.
