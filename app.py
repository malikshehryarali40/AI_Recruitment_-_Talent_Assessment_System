"""Evidence-first recruitment workspace; provider calls require authorized documents."""
from __future__ import annotations

import tempfile
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from zipfile import ZipFile, BadZipFile

import streamlit as st
from config import get_gemini_api_key, get_gemini_model

st.set_page_config(page_title="Talent Assessment | Recruitment AI", page_icon="🎯", layout="wide", initial_sidebar_state="expanded")

STYLE = """
<style>
:root { --ink:#162238; --sub:#57647c; --surface:#fff; --line:#dde4ee; --accent:#5a49ca; }
[data-testid="stAppViewContainer"],[data-testid="stHeader"] {background:#f3f6fa;}
[data-testid="stAppViewContainer"] [data-testid="stMainBlockContainer"]{max-width:1450px;padding:4.6rem 2.6rem 2.1rem}
[data-testid="stMain"] {color:#162238;}
[data-testid="stMain"] h1,[data-testid="stMain"] h2,[data-testid="stMain"] h3,
[data-testid="stMain"] h4,[data-testid="stMain"] label,[data-testid="stMain"] p {color:#26354b;}
[data-testid="stMain"] [data-testid="stCaptionContainer"],[data-testid="stMain"] [data-testid="stCaptionContainer"] *{color:#64758a!important;}
[data-testid="stSidebar"] {background:#142039;border-right:1px solid #253550;}
[data-testid="stSidebar"] h3,[data-testid="stSidebar"] p,[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],[data-testid="stSidebar"] .brand {color:#e5edf9;}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],[data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {color:#b7c8df!important;opacity:1!important;}
[data-testid="stSidebarCollapseButton"] button,[data-testid="stSidebarCollapseButton"] svg{color:#aabddd!important;}
[data-testid="stSidebar"] hr {border-color:#34415d;}
[data-testid="stSidebar"] [data-testid="stSidebarContent"]{padding-top:1rem;}
.brand{display:flex;gap:11px;align-items:center;margin:.2rem 0 1.4rem}
.brand-icon{height:44px;width:44px;border-radius:13px;background:#6b5be3;display:grid;place-items:center;font-size:20px;color:white;font-weight:800;flex-shrink:0}
.brand-title{font-size:18px;font-weight:700;line-height:1.2;letter-spacing:-.3px}
.brand-over{font-size:9px;font-weight:700;color:#aeb7d4;letter-spacing:1.8px;margin-top:4px}
.sidebar-box{border:1px solid #435473;background:#1a2a47;border-radius:12px;padding:13px 14px;margin:.3rem 0 1rem}
.sb-kicker{font-size:10px;letter-spacing:1.28px;font-weight:700;color:#aabddd;margin-bottom:7px}
.sb-text{font-size:12px;line-height:1.5;color:#d7e2f6;overflow-wrap:anywhere}
.dot{width:7px;height:7px;display:inline-block;border-radius:50%;margin-right:7px;background:#82d7ba;vertical-align:1px}
.dot.amber{background:#efc26d}
.hero{display:flex;align-items:center;gap:24px;justify-content:space-between;overflow:hidden;padding:30px 34px;background:radial-gradient(ellipse at 90% 56%,#413b99 0%,transparent 53%),linear-gradient(125deg,#222f54,#283468 69%,#352b79);color:#f7f7ff;border:1px solid #333b78;border-radius:20px;box-shadow:0 12px 34px #2b36521c;margin-bottom:8px}
.hero-text{min-width:0;max-width:720px}
.kicker{font-size:10px;letter-spacing:1.75px;font-weight:700;color:#c0c5ee;margin-bottom:8px}
.hero h1{margin:0;font-weight:730;letter-spacing:-1.22px;line-height:1.12;font-size:clamp(26px,3.1vw,43px);color:#f7f7ff!important;padding:0}
.hero p{font-size:14px;line-height:1.6;margin:10px 0 0;color:#d2daf2!important;max-width:620px}
.hero-chip{display:inline-flex;gap:7px;align-items:center;border:1px solid #7874b8;background:#484483a0;color:#e6e3ff;font-size:10px;font-weight:650;padding:5px 9px;border-radius:999px;margin-top:16px}
.hero-art{flex-shrink:0;max-width:270px;width:23%;height:auto}
.metric-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:12px 0 16px}
.metric{background:white;border:1px solid var(--line);border-radius:13px;padding:15px 16px;min-height:105px;box-shadow:0 2px 5px #20365308}
.metric-top{display:flex;justify-content:space-between;align-items:center;color:#61718a;font-size:11px;font-weight:650;letter-spacing:.15px}
.metric-icon{display:grid;place-items:center;width:28px;height:28px;color:#6351cc;background:#eeebff;border-radius:8px;font-size:13px;font-weight:700}
.metric-value{font-size:25px;font-weight:750;letter-spacing:-.8px;color:#18253c;margin-top:6px;line-height:1.25}
.metric-meta{color:#62738a;font-size:10px;line-height:1.4;margin-top:3px}
.step-line{display:flex;gap:12px;align-items:flex-start;margin:2px 0 12px}
.step-num{width:35px;height:35px;border-radius:10px;background:#edeaff;display:grid;place-items:center;color:#5444bc;font-size:13px;font-weight:750;flex-shrink:0}
.step-line h3{font-size:16px!important;line-height:1.25;margin:0!important;padding:0!important}
.step-line p{font-size:12px;margin:4px 0 0;color:#64758a!important}
.notice{font-size:12px;border-left:3px solid #8574e2;padding:12px 14px;background:#f0edff;color:#51428b;border-radius:8px;line-height:1.6;margin:4px 0}
.status{border:1px solid #d6e5e2;background:#eff8f5;color:#236b55;border-radius:10px;padding:9px 12px;font-size:12px;font-weight:600;margin:4px 0}
.flow-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:1rem 0}
.flow-card{background:white;border:1px solid var(--line);border-radius:12px;padding:16px;min-height:145px;position:relative}
.flow-card.manager{border-top:3px solid #268c70}.flow-card.supervisor{border-top:3px solid #6b5be3}
.flow-count{font-size:11px;letter-spacing:1px;color:#6656cf;font-weight:700}
.flow-role{display:block;font-size:14px;line-height:1.25;color:#1b2943;font-weight:720;margin:.6rem 0 .35rem}
.flow-desc{font-size:11.5px;line-height:1.45;color:#5a6b84}.flow-type{font-size:9px;font-weight:700;color:#526985;letter-spacing:.7px;margin-top:9px}
.empty-report{padding:38px 20px;background:white;border:1px dashed #b8c4d9;border-radius:13px;text-align:center}
.empty-report h3{font-size:18px!important}.empty-report p{font-size:13px;color:#607088!important}
[data-testid="stVerticalBlockBorderWrapper"]{background:white;border-radius:14px!important;border-color:#dce4ef!important}
[data-testid="stFileUploaderDropzone"]{background:#f5f7fc;border:1px dashed #a5b5cf;border-radius:10px}
[data-testid="stFileUploaderDropzone"] button{color:#334262;background:white;border:1px solid #b9c4d7;}
[data-testid="stFileUploaderDropzoneInstructions"] small,[data-testid="stFileUploaderDropzoneInstructions"] span{color:#51627b}
[data-testid="stBaseButton-primary"]{background:#6150cc!important;border:1px solid #6150cc!important;color:white!important;font-weight:650!important;border-radius:9px}
[data-testid="stBaseButton-primary"]:hover{background:#4d3db3!important}
[data-testid="stBaseButton-primary"] p{color:white!important}
[data-testid="stBaseButton-secondary"],[data-testid="stDownloadButton"] button{background:white;color:#31405a;border:1px solid #c9d3e2;border-radius:9px}
[data-testid="stTabs"] [role="tablist"]{gap:1.25rem;border-bottom:1px solid #d7e0ed}
[data-testid="stTabs"] button[role="tab"]{font-weight:650;color:#697991}
[data-testid="stTabs"] button[aria-selected="true"]{color:#5140bd}
[data-baseweb="tab-highlight"]{background:#6150cc!important}
[data-testid="stTextArea"] textarea{background:#f8fafc;color:#20324b;border:1px solid #ced9e6}
@media(max-width:900px){[data-testid="stAppViewContainer"] [data-testid="stMainBlockContainer"]{padding:4.3rem 1.2rem 1.8rem}.hero{padding:24px}.flow-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:600px){[data-testid="stAppViewContainer"] [data-testid="stMainBlockContainer"]{padding:4.2rem .9rem 1.4rem}.hero{padding:22px 18px;border-radius:14px}.hero-art{display:none}.hero p{font-size:12px;line-height:1.5}.metric-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}.metric{padding:12px;min-height:96px}.metric-value{font-size:21px}.flow-grid{grid-template-columns:1fr 1fr;gap:9px}.flow-card{padding:11px;min-height:140px}.flow-role{font-size:12px}.flow-desc{font-size:10.5px}.metric-top{font-size:10px}[data-testid="stTabs"] [role="tablist"]{gap:.6rem}}
</style>
"""

st.markdown(STYLE, unsafe_allow_html=True)
api_key = get_gemini_api_key()
model_name = get_gemini_model()

MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_DOCUMENTS = 12
MAX_TOTAL_CHARS = 120_000


class UploadValidationError(ValueError):
    """Known safe input validation message."""


def validate_upload(upload):
    """Reject oversized/unsupported archives before parsing; filesystem uses generated names."""
    suffix = Path(upload.name).suffix.lower()
    if suffix not in {".pdf", ".docx"}:
        raise UploadValidationError("Only PDF and DOCX files are supported.")
    if upload.size <= 0 or upload.size > MAX_FILE_BYTES:
        raise UploadValidationError("Each document must be non-empty and at most 10 MB.")
    if suffix == ".docx":
        try:
            with ZipFile(upload) as archive:
                entries = archive.infolist()
                if len(entries) > 2000 or sum(entry.file_size for entry in entries) > 45 * 1024 * 1024:
                    raise UploadValidationError("DOCX document is too large when unpacked.")
        except BadZipFile as exc:
            raise UploadValidationError("A DOCX document is invalid.") from exc
        finally:
            upload.seek(0)
    return suffix


def step(title, desc, number):
    st.markdown(f'<div class="step-line"><span class="step-num">{number}</span><div><h3>{title}</h3><p>{desc}</p></div></div>', unsafe_allow_html=True)


def metric(label, value, sub, icon):
    return f'<div class="metric"><div class="metric-top">{escape(label)} <span class="metric-icon">{escape(icon)}</span></div><div class="metric-value">{escape(value)}</div><div class="metric-meta">{escape(sub)}</div></div>'


def clear_report():
    for key in ("final_report", "report_timestamp", "candidate_count", "jd_filename"):
        st.session_state.pop(key, None)


stages = [
    ("01", "Job analyzer", "Extract role requirements and distinguish mandatory from preferred.", "Specialist", ""),
    ("02", "Resume parser", "Build candidate profiles using documented evidence.", "Specialist", ""),
    ("03", "Job analysis manager", "Review structure and identify incomplete information.", "Manager", "manager"),
    ("04", "Skills matcher", "Compare job-related evidence; missing evidence is unknown.", "Specialist", ""),
    ("05", "Interview generator", "Prepare role-related verification questions.", "Specialist", ""),
    ("06", "Evaluation specialist", "Summarize job-related strengths and evidence gaps.", "Specialist", ""),
    ("07", "Assessment manager", "Check consistency and remove unsupported conclusions.", "Manager", "manager"),
    ("08", "Chief supervisor", "Prepare a complete report for independent review.", "Supervisor", "supervisor"),
]

with st.sidebar:
    st.markdown('<div class="brand"><div class="brand-icon">TA</div><div><div class="brand-title">Talent Assessment</div><div class="brand-over">RECRUITMENT AI STUDIO</div></div></div>', unsafe_allow_html=True)
    status_text = "Key configured" if api_key else "API key required"
    st.markdown(f'<div class="sidebar-box"><div class="sb-kicker">PROVIDER CONFIGURATION</div><div class="sb-text"><span class="dot {" " if api_key else "amber"}"></span>{status_text}</div><div class="sb-text" style="margin-top:8px">Model: {escape(model_name)}</div><div class="sb-text" style="margin-top:6px">Live provider health is checked when running an assessment.</div></div>', unsafe_allow_html=True)
    if not api_key:
        st.caption("Add GEMINI_API_KEY to Streamlit Secrets or your environment. Never commit credentials.")
    st.divider()
    st.markdown("### Evidence workflow")
    st.caption("01 · Upload job description")
    st.caption("02 · Upload candidate documents")
    st.caption("03 · Run eight sequential agents")
    st.caption("04 · Verify and export")
    st.divider()
    st.markdown("### Human review")
    st.caption("Decision support only. Review every evidence claim against its source. Do not automatically rank, reject or select applicants.")

st.markdown("""
<div class="hero"><div class="hero-text"><div class="kicker">TALENT OPERATIONS · EVIDENCE WORKSPACE</div>
<h1>Better interviews.<br>Better-informed reviews.</h1>
<p>Transform role descriptions and resumes into a structured, job-related review brief. Compare documented evidence, prepare interview questions, and keep decisions in human hands.</p>
<div class="hero-chip"><span class="dot"></span> CrewAI · Gemini · Human reviewer</div></div>
<svg class="hero-art" viewBox="0 0 280 172" fill="none" aria-hidden="true">
<rect x="20" y="12" width="240" height="148" rx="16" fill="#ffffff" fill-opacity=".07" stroke="#a9b5ff" stroke-opacity=".36"/>
<rect x="40" y="32" width="82" height="102" rx="10" fill="#e4e7ff" fill-opacity=".18" stroke="#a9b5ff" stroke-opacity=".62"/>
<circle cx="81" cy="58" r="13" fill="#a4aaff"/><path d="M60 88q21-28 42 0v5H60Z" fill="#7e8fe4"/>
<path d="M54 110h54m-54 10h34" stroke="#bdc5ff" stroke-linecap="round" stroke-width="4"/>
<rect x="140" y="32" width="100" height="28" rx="7" fill="#e4e7ff" fill-opacity=".12" stroke="#a1addc" stroke-opacity=".55"/>
<rect x="140" y="69" width="100" height="28" rx="7" fill="#e4e7ff" fill-opacity=".12" stroke="#a1addc" stroke-opacity=".55"/>
<rect x="140" y="106" width="100" height="28" rx="7" fill="#e4e7ff" fill-opacity=".12" stroke="#a1addc" stroke-opacity=".55"/>
<g stroke="#8bf0c4" stroke-width="2.7" stroke-linecap="round" stroke-linejoin="round"><path d="m150 46 5 5 9-10"/><path d="m150 83 5 5 9-10"/><path d="m150 120 5 5 9-10"/></g><g stroke="#a9b5ef" stroke-width="3" stroke-linecap="round"><path d="M176 43h51m-51 7h33M176 80h51m-51 7h37M176 117h51m-51 7h29"/></g>
</svg></div>
""", unsafe_allow_html=True)
st.markdown('<div class="metric-grid">' + "".join([
    metric("Specialist system", "8 agents", "Three-tier team", "A"),
    metric("Workflow", "8 tasks", "Sequential evidence review", "↗"),
    metric("Document formats", "PDF / DOCX", "Text-readable files", "□"),
    metric("Session reports", "1 ready" if "final_report" in st.session_state else "0 ready", "Current private session", "✓"),
]) + '</div>', unsafe_allow_html=True)

assess, workflow, report = st.tabs(["Assessment workspace", "Agent workflow", "Final report"])
with assess:
    st.markdown("### Prepare your assessment")
    st.caption("Add one role description and up to 12 candidate documents. Individual files may be up to 10 MB.")
    col_jd, col_resume = st.columns(2, gap="medium")
    with col_jd:
        with st.container(border=True):
            step("Job description", "Required role, skills and relevant expectations.", "01")
            jd_file = st.file_uploader("Job description (PDF / DOCX)", type=["pdf", "docx"], key="jd_upload", max_upload_size=10)
            if jd_file is not None:
                st.caption(f"Uploaded: {jd_file.name} · {jd_file.size / 1024:,.1f} KB")
    with col_resume:
        with st.container(border=True):
            step("Candidate resumes", "Documented skills and work experience.", "02")
            resume_files = st.file_uploader("Candidate resumes (PDF / DOCX)", type=["pdf", "docx"], accept_multiple_files=True, key="resume_upload", max_upload_size=10)
            if resume_files:
                st.caption(f"{len(resume_files)} candidate document(s) ready")

    with st.container(border=True):
        step("Review & generate", "The assessment stays in this session until you download or clear it.", "03")
        st.markdown('<div class="notice">Only upload documents you are authorized to process. Extracted text is transmitted to the configured Gemini service for analysis. Remove sensitive identifiers and unrelated personal information. No automated hiring decision is provided.</div>', unsafe_allow_html=True)
        authorized = st.checkbox("I have permission to process these documents and will use the output only for human review.", value=False)
        run_clicked = st.button("Run recruitment assessment", type="primary", width="stretch")
        if run_clicked:
            if not api_key:
                st.error("Gemini API key is not configured. Add GEMINI_API_KEY to Streamlit Secrets or your environment.")
            elif jd_file is None:
                st.error("Upload one job description.")
            elif not resume_files:
                st.error("Upload at least one candidate resume.")
            elif len(resume_files) > MAX_DOCUMENTS:
                st.error(f"Upload at most {MAX_DOCUMENTS} candidate documents per assessment.")
            elif not authorized:
                st.error("Confirm document processing authorization before continuing.")
            else:
                try:
                    from document_reader import read_document
                    # Use generated local filenames so untrusted upload names cannot overwrite files.
                    with tempfile.TemporaryDirectory(prefix="talent_review_") as temp_dir:
                        temp = Path(temp_dir)
                        jd_path = temp / ("job" + validate_upload(jd_file))
                        jd_path.write_bytes(jd_file.getvalue())
                        job_text = read_document(jd_path).strip()
                        if not job_text:
                            raise UploadValidationError("No readable text found in the job description. Scanned documents may require OCR first.")
                        candidate_text = []
                        total = len(job_text)
                        for i, resume in enumerate(resume_files, 1):
                            path = temp / (f"candidate_{i}" + validate_upload(resume))
                            path.write_bytes(resume.getvalue())
                            text = read_document(path).strip()
                            if not text:
                                raise UploadValidationError(f"Candidate document {i} contains no readable text.")
                            total += len(text)
                            if total > MAX_TOTAL_CHARS:
                                raise UploadValidationError("Combined extracted text is too long. Use shorter, role-relevant documents.")
                            # Unique stable identifier avoids overwrite and reduces unnecessary identity exposure.
                            candidate_text.append(f"Candidate document {i}\n{text}")
                    from recruitment import run_recruitment
                    with st.spinner("Running the eight-agent evidence workflow. This can take a few minutes…"):
                        result = run_recruitment(job_text, "\n\n".join(candidate_text))
                        final_report = str(result).strip()
                    if not final_report:
                        raise ValueError("The assessment returned no report. Try again.")
                    st.session_state.update(final_report=final_report, report_timestamp=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), candidate_count=len(candidate_text), jd_filename=Path(jd_file.name).name)
                    st.success("Assessment complete. Open Final report to verify and download it.")
                except UploadValidationError as error:
                    st.error(str(error))
                except ValueError:
                    # Only known validation messages are shown; provider errors may contain private data.
                    st.error("The documents could not be processed. Check file validity, permissions, readable text and length.")
                except Exception:
                    st.error("Assessment could not be completed. Check provider configuration, model access and quota, then retry. No private document contents or credentials have been displayed.")
        if "final_report" in st.session_state:
            st.caption("A completed report is available in the Final report tab.")

with workflow:
    st.markdown("### Eight-step recruitment workflow")
    st.caption("The existing sequential CrewAI pipeline passes prior outputs to the next relevant specialist or manager. This diagram describes configured steps, not live task progress.")
    st.markdown('<div class="flow-grid">' + "".join(
        f'<div class="flow-card {css}"><span class="flow-count">STEP {num}</span><span class="flow-role">{role}</span><div class="flow-desc">{desc}</div><div class="flow-type">{tier.upper()}</div></div>' for num, role, desc, tier, css in stages
    ) + '</div>', unsafe_allow_html=True)
    st.markdown('<div class="notice">Independent human verification matters at every stage. The workflow cannot determine whether missing resume evidence means a skill is absent, and does not replace a structured interview.</div>', unsafe_allow_html=True)

with report:
    if "final_report" in st.session_state:
        st.markdown("### Final assessment brief")
        st.caption("AI-generated draft · verify against the job description and source documents before use.")
        left, middle, right = st.columns(3)
        left.metric("Candidate documents", st.session_state.get("candidate_count", 0))
        middle.metric("Status", "Draft for review")
        right.caption(f"Generated: {st.session_state.get('report_timestamp', 'Unknown')}")
        st.caption(f"Job file: {st.session_state.get('jd_filename', 'Unknown')}")
        # Plain text rendering prevents remote image or HTML injection via model output.
        st.text_area("Report preview", value=st.session_state["final_report"], height=420, disabled=True)
        a, b = st.columns(2)
        a.download_button("Download report (.txt)", st.session_state["final_report"], file_name="Final_Recruitment_Report.txt", mime="text/plain", type="primary", width="stretch")
        b.button("Clear report from session", on_click=clear_report, width="stretch")
    else:
        st.markdown('<div class="empty-report"><h3>No assessment report yet</h3><p>Upload authorized role and candidate documents, then run the assessment in the workspace.</p></div>', unsafe_allow_html=True)

st.divider()
st.caption("Recruitment AI Studio · Evidence support, never automated selection. Configure access controls before using this application with real candidate data.")
