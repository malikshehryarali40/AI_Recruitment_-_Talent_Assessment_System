import sys
import tempfile
from datetime import datetime
from pathlib import Path

import streamlit as st

# Add backend folder to Python path
BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from config import get_gemini_api_key, get_gemini_model  # noqa: E402

# Page configuration
st.set_page_config(
    page_title="AI Recruitment & Talent Assessment",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for modern dashboard styling
st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #1d4ed8 100%);
        padding: 1.75rem 2rem;
        border-radius: 14px;
        color: #f8fafc;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.15);
    }
    .main-header h1 {
        margin: 0;
        font-size: 1.9rem;
        font-weight: 700;
        letter-spacing: -0.02em;
    }
    .main-header p {
        margin: 0.45rem 0 0 0;
        color: #cbd5e1;
        font-size: 0.98rem;
    }
    .metric-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    .metric-label {
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #64748b;
        font-weight: 600;
    }
    .metric-value {
        font-size: 1.35rem;
        font-weight: 700;
        color: #0f172a;
        margin-top: 0.25rem;
    }
    .stage-card {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-left: 4px solid #2563eb;
        border-radius: 10px;
        padding: 0.85rem 1rem;
        margin-bottom: 0.65rem;
    }
    .stage-title {
        font-weight: 700;
        color: #0f172a;
        font-size: 0.92rem;
    }
    .stage-desc {
        color: #475569;
        font-size: 0.82rem;
        margin-top: 0.2rem;
    }
    .status-pill-ok {
        display: inline-block;
        padding: 0.25rem 0.65rem;
        border-radius: 999px;
        background: #dcfce7;
        color: #166534;
        font-weight: 600;
        font-size: 0.8rem;
    }
    .status-pill-warn {
        display: inline-block;
        padding: 0.25rem 0.65rem;
        border-radius: 999px;
        background: #fef3c7;
        color: #92400e;
        font-weight: 600;
        font-size: 0.8rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Resolve configuration
api_key = get_gemini_api_key()
model_name = get_gemini_model()

# Sidebar
with st.sidebar:
    st.markdown("### ⚙️ System Status")
    if api_key:
        st.markdown(
            '<span class="status-pill-ok">● Gemini API Connected</span>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<span class="status-pill-warn">● GEMINI_API_KEY Missing</span>',
            unsafe_allow_html=True,
        )
        st.info(
            "Configure `GEMINI_API_KEY` in your environment or Streamlit Cloud Secrets "
            "(`App Settings → Secrets`) to run assessments."
        )

    st.caption(f"**Model:** `{model_name}`")
    st.divider()

    st.markdown("### 🤖 8-Agent Architecture")
    st.markdown(
        """
        - **Level 0:** Chief Recruitment Supervisor
        - **Level 1:** Job Analysis Manager, Candidate Assessment Manager
        - **Level 2:** Job Analyzer, Resume Parser, Skills Matcher, Interview Generator, Evaluation Specialist
        """
    )
    st.divider()
    st.caption(
        "⚖️ **Human-in-the-Loop:** This system provides evidence-based assessments only. "
        "Final hiring decisions remain with human recruiters."
    )

# Hero Header
st.markdown(
    """
    <div class="main-header">
        <h1>🎯 AI Recruitment & Talent Assessment Dashboard</h1>
        <p>Multi-agent CrewAI + Gemini pipeline for structured job analysis, candidate profiling, skills matching, and interview preparation.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Top KPI Cards
col_m1, col_m2, col_m3, col_m4 = st.columns(4)
with col_m1:
    st.markdown(
        '<div class="metric-card"><div class="metric-label">CrewAI Agents</div>'
        '<div class="metric-value">8 Agents</div></div>',
        unsafe_allow_html=True,
    )
with col_m2:
    st.markdown(
        '<div class="metric-card"><div class="metric-label">Workflow</div>'
        '<div class="metric-value">8 Sequential Tasks</div></div>',
        unsafe_allow_html=True,
    )
with col_m3:
    st.markdown(
        '<div class="metric-card"><div class="metric-label">Supported Formats</div>'
        '<div class="metric-value">PDF & DOCX</div></div>',
        unsafe_allow_html=True,
    )
with col_m4:
    api_status_text = "Ready" if api_key else "Key Required"
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">API Status</div>'
        f'<div class="metric-value">{api_status_text}</div></div>',
        unsafe_allow_html=True,
    )

st.write("")

# Main Tabs
tab_assess, tab_workflow, tab_report = st.tabs(
    ["📄 Assessment Workspace", "🔄 Agent Workflow", "📊 Final Report"]
)

with tab_assess:
    col_jd, col_res = st.columns(2, gap="large")

    with col_jd:
        st.subheader("1. Upload Job Description")
        st.caption("Upload the target role description in PDF or DOCX format.")
        jd_file = st.file_uploader(
            "Job Description (PDF / DOCX)",
            type=["pdf", "docx"],
            key="jd_upload",
        )
        if jd_file is not None:
            st.success(f"Loaded: **{jd_file.name}** ({jd_file.size:,} bytes)")

    with col_res:
        st.subheader("2. Upload Candidate Resumes")
        st.caption("Upload one or more candidate resumes in PDF or DOCX format.")
        resume_files = st.file_uploader(
            "Candidate Resumes (PDF / DOCX)",
            type=["pdf", "docx"],
            accept_multiple_files=True,
            key="resume_upload",
        )
        if resume_files:
            st.success(f"Loaded **{len(resume_files)}** candidate resume(s).")
            for rf in resume_files:
                st.caption(f"• {rf.name} ({rf.size:,} bytes)")

    st.divider()

    run_clicked = st.button(
        "🚀 Run Recruitment Assessment",
        type="primary",
        use_container_width=True,
    )

    if run_clicked:
        if not api_key:
            st.error(
                "GEMINI_API_KEY is not configured. Please add it to your environment "
                "or Streamlit Cloud Secrets before running an assessment."
            )
        elif jd_file is None:
            st.error("Please upload a job description.")
        elif not resume_files:
            st.error("Please upload at least one candidate resume.")
        else:
            try:
                from document_reader import read_document
                from recruitment import run_recruitment

                with tempfile.TemporaryDirectory() as temp_dir:
                    temp_dir_path = Path(temp_dir)

                    # Save and read job description
                    jd_path = temp_dir_path / jd_file.name
                    jd_path.write_bytes(jd_file.getvalue())
                    job_description_text = read_document(jd_path)

                    # Read candidate resumes
                    candidate_resumes = {}
                    for resume in resume_files:
                        resume_path = temp_dir_path / resume.name
                        resume_path.write_bytes(resume.getvalue())
                        candidate_name = Path(resume.name).stem
                        candidate_resumes[candidate_name] = read_document(resume_path)

                    # Combine candidate resume text
                    candidate_resume_text = ""
                    for name, resume_text in candidate_resumes.items():
                        candidate_resume_text += f"\n\nCandidate: {name}\n{resume_text}"

                    if not job_description_text.strip():
                        st.error("No readable text found in the job description.")
                    elif any(not text.strip() for text in candidate_resumes.values()):
                        st.error("At least one resume contains no readable text.")
                    else:
                        with st.spinner(
                            "Running 8-agent sequential recruitment assessment... This may take a minute."
                        ):
                            result = run_recruitment(
                                job_description_text,
                                candidate_resume_text,
                            )

                        final_report = str(result)
                        st.session_state["final_report"] = final_report
                        st.session_state["report_timestamp"] = datetime.now().strftime(
                            "%Y-%m-%d %H:%M:%S"
                        )
                        st.session_state["candidate_count"] = len(candidate_resumes)
                        st.session_state["jd_filename"] = jd_file.name

                        st.success(
                            "Recruitment assessment completed! View the results in the **📊 Final Report** tab."
                        )

            except Exception as error:
                st.error(f"An error occurred: {error}")

with tab_workflow:
    st.subheader("8-Agent Sequential Recruitment Pipeline")
    st.caption(
        "Each task runs sequentially, passing structured context to downstream specialists and managers."
    )

    workflow_svg = """
    <div style="overflow-x:auto; padding: 0.5rem 0;">
      <svg width="960" height="170" viewBox="0 0 960 170" xmlns="http://www.w3.org/2000/svg" style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;">
        <defs>
          <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
            <path d="M 0 1 L 10 5 L 0 9 z" fill="#64748b"/>
          </marker>
        </defs>
        <!-- Row 1: Tasks 1-4 -->
        <rect x="10" y="15" width="200" height="54" rx="10" fill="#eff6ff" stroke="#3b82f6" stroke-width="1.5"/>
        <text x="110" y="38" text-anchor="middle" font-size="12" font-weight="700" fill="#1e3a8a">1. Job Analyzer</text>
        <text x="110" y="55" text-anchor="middle" font-size="10" fill="#475569">Extract JD requirements</text>

        <line x1="210" y1="42" x2="245" y2="42" stroke="#64748b" stroke-width="1.5" marker-end="url(#arrow)"/>

        <rect x="250" y="15" width="200" height="54" rx="10" fill="#eff6ff" stroke="#3b82f6" stroke-width="1.5"/>
        <text x="350" y="38" text-anchor="middle" font-size="12" font-weight="700" fill="#1e3a8a">2. Resume Parser</text>
        <text x="350" y="55" text-anchor="middle" font-size="10" fill="#475569">Extract candidate profiles</text>

        <line x1="450" y1="42" x2="485" y2="42" stroke="#64748b" stroke-width="1.5" marker-end="url(#arrow)"/>

        <rect x="490" y="15" width="200" height="54" rx="10" fill="#f0fdf4" stroke="#22c55e" stroke-width="1.5"/>
        <text x="590" y="38" text-anchor="middle" font-size="12" font-weight="700" fill="#14532d">3. Job Analysis Manager</text>
        <text x="590" y="55" text-anchor="middle" font-size="10" fill="#475569">Verify &amp; structure inputs</text>

        <line x1="690" y1="42" x2="725" y2="42" stroke="#64748b" stroke-width="1.5" marker-end="url(#arrow)"/>

        <rect x="730" y="15" width="210" height="54" rx="10" fill="#eff6ff" stroke="#3b82f6" stroke-width="1.5"/>
        <text x="835" y="38" text-anchor="middle" font-size="12" font-weight="700" fill="#1e3a8a">4. Skills Matcher</text>
        <text x="835" y="55" text-anchor="middle" font-size="10" fill="#475569">Compare skills &amp; evidence</text>

        <!-- Connector down -->
        <path d="M 835 69 L 835 88 L 110 88 L 110 102" fill="none" stroke="#64748b" stroke-width="1.5" marker-end="url(#arrow)"/>

        <!-- Row 2: Tasks 5-8 -->
        <rect x="10" y="105" width="200" height="54" rx="10" fill="#eff6ff" stroke="#3b82f6" stroke-width="1.5"/>
        <text x="110" y="128" text-anchor="middle" font-size="12" font-weight="700" fill="#1e3a8a">5. Interview Generator</text>
        <text x="110" y="145" text-anchor="middle" font-size="10" fill="#475569">Targeted questions</text>

        <line x1="210" y1="132" x2="245" y2="132" stroke="#64748b" stroke-width="1.5" marker-end="url(#arrow)"/>

        <rect x="250" y="105" width="200" height="54" rx="10" fill="#eff6ff" stroke="#3b82f6" stroke-width="1.5"/>
        <text x="350" y="128" text-anchor="middle" font-size="12" font-weight="700" fill="#1e3a8a">6. Evaluation Specialist</text>
        <text x="350" y="145" text-anchor="middle" font-size="10" fill="#475569">Evidence-based summary</text>

        <line x1="450" y1="132" x2="485" y2="132" stroke="#64748b" stroke-width="1.5" marker-end="url(#arrow)"/>

        <rect x="490" y="105" width="200" height="54" rx="10" fill="#f0fdf4" stroke="#22c55e" stroke-width="1.5"/>
        <text x="590" y="128" text-anchor="middle" font-size="12" font-weight="700" fill="#14532d">7. Assessment Manager</text>
        <text x="590" y="145" text-anchor="middle" font-size="10" fill="#475569">Quality &amp; consistency check</text>

        <line x1="690" y1="132" x2="725" y2="132" stroke="#64748b" stroke-width="1.5" marker-end="url(#arrow)"/>

        <rect x="730" y="105" width="210" height="54" rx="10" fill="#faf5ff" stroke="#9333ea" stroke-width="1.5"/>
        <text x="835" y="128" text-anchor="middle" font-size="12" font-weight="700" fill="#581c87">8. Chief Supervisor</text>
        <text x="835" y="145" text-anchor="middle" font-size="10" fill="#475569">Final report for human review</text>
      </svg>
    </div>
    """
    st.markdown(workflow_svg, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            '<div class="stage-card"><div class="stage-title">Department 1: Job & Resume Analysis</div>'
            '<div class="stage-desc">Job Analyzer, Resume Parser, and Job Analysis Manager extract and validate structured requirements and candidate profiles.</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            '<div class="stage-card"><div class="stage-title">Department 2: Candidate Assessment & Reporting</div>'
            '<div class="stage-desc">Skills Matcher, Interview Generator, Evaluation Specialist, Assessment Manager, and Chief Supervisor compile the final report.</div></div>',
            unsafe_allow_html=True,
        )

with tab_report:
    if "final_report" in st.session_state:
        st.subheader("Final Recruitment Assessment Report")
        meta_col1, meta_col2, meta_col3 = st.columns(3)
        meta_col1.metric("Job Description", st.session_state.get("jd_filename", "N/A"))
        meta_col2.metric("Candidates Assessed", st.session_state.get("candidate_count", 0))
        meta_col3.metric("Generated At", st.session_state.get("report_timestamp", "N/A"))

        st.markdown("---")
        st.markdown(st.session_state["final_report"])

        st.download_button(
            label="⬇️ Download Recruitment Report (.txt)",
            data=st.session_state["final_report"],
            file_name="Final_Recruitment_Report.txt",
            mime="text/plain",
            type="primary",
        )
    else:
        st.info(
            "No assessment report generated yet. Upload a job description and candidate resumes "
            "in the **📄 Assessment Workspace** tab and click **Run Recruitment Assessment**."
        )

st.divider()
st.caption("AI-assisted assessment system. Final recruitment decisions remain with human recruiters.")
