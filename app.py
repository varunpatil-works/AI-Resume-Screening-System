import re
import time
import pandas as pd
import streamlit as st

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

st.set_page_config(
    page_title="AI Recruitment Intelligence Platform",
    page_icon="🤖",
    layout="wide",
)

# Common skills catalog + dynamic extraction from Job Description
BASE_SKILLS = [
    "python", "sql", "fastapi", "flask", "django", "aws", "azure", "gcp",
    "docker", "kubernetes", "git", "linux", "machine learning", "deep learning",
    "nlp", "llm", "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch",
    "spark", "airflow", "postgresql", "mysql", "mongodb", "redis", "rest api",
    "ci/cd", "terraform", "power bi", "tableau", "excel", "java", "javascript",
    "typescript", "react", "node.js", "communication", "leadership", "agile"
]

PIPELINE_STAGES = [
    ("parser", "📄 Parser Agent", "Extracting text & metadata"),
    ("matcher", "🧠 Skill Matching Agent", "Comparing skills vs. JD"),
    ("ranker", "🏆 Ranking Agent", "Scoring & ordering talent"),
    ("reporter", "📋 Report Agent", "Building gaps & risk notes"),
    ("decider", "🤖 Decision Agent", "Final hire & interview plan"),
]


def render_animated_agent_stage(theme: str = "neural_aurora", pause: bool = False):
    """Renders a visible animated backdrop stage using Streamlit's st.html."""
    anim_state = "paused" if pause else "running"

    palettes = {
        "neural_aurora": {
            "bg_start": "#0b152b",
            "bg_end": "#120c24",
            "c1": "rgba(56, 189, 248, 0.42)",
            "c2": "rgba(168, 85, 247, 0.38)",
            "c3": "rgba(16, 185, 129, 0.28)",
            "grid": "rgba(125, 211, 252, 0.11)",
        },
        "gta_vice_gold": {
            "bg_start": "#1a1208",
            "bg_end": "#220c1d",
            "c1": "rgba(245, 197, 24, 0.44)",
            "c2": "rgba(236, 72, 153, 0.34)",
            "c3": "rgba(34, 211, 238, 0.26)",
            "grid": "rgba(250, 204, 21, 0.12)",
        },
        "emerald_matrix": {
            "bg_start": "#071d17",
            "bg_end": "#091626",
            "c1": "rgba(16, 185, 129, 0.40)",
            "c2": "rgba(34, 211, 238, 0.32)",
            "c3": "rgba(163, 230, 53, 0.25)",
            "grid": "rgba(52, 211, 153, 0.12)",
        },
    }
    p = palettes.get(theme, palettes["neural_aurora"])

    html_block = (
        "<style>"
        ".fx-stage-wrap {"
        "  position: relative;"
        "  border-radius: 18px;"
        "  overflow: hidden;"
        "  padding: 28px 24px;"
        "  margin-bottom: 18px;"
        "  border: 1px solid rgba(255, 255, 255, 0.16);"
        f"  background: linear-gradient(135deg, {p['bg_start']}, {p['bg_end']});"
        "  box-shadow: 0 14px 36px rgba(0, 0, 0, 0.45);"
        "}"
        ".fx-grid-bg {"
        "  position: absolute;"
        "  inset: -40px;"
        "  background-image:"
        f"    linear-gradient(to right, {p['grid']} 1px, transparent 1px),"
        f"    linear-gradient(to bottom, {p['grid']} 1px, transparent 1px);"
        "  background-size: 36px 36px;"
        "  animation: fxGridMove 14s linear infinite;"
        f"  animation-play-state: {anim_state};"
        "  pointer-events: none;"
        "}"
        ".fx-blob {"
        "  position: absolute;"
        "  border-radius: 50%;"
        "  filter: blur(42px);"
        "  pointer-events: none;"
        f"  animation-play-state: {anim_state};"
        "}"
        ".fx-blob-1 {"
        "  width: 260px;"
        "  height: 260px;"
        "  top: -70px;"
        "  left: -40px;"
        f"  background: {p['c1']};"
        "  animation: fxBlobA 8s ease-in-out infinite alternate;"
        "}"
        ".fx-blob-2 {"
        "  width: 300px;"
        "  height: 300px;"
        "  bottom: -90px;"
        "  right: -30px;"
        f"  background: {p['c2']};"
        "  animation: fxBlobB 10s ease-in-out infinite alternate;"
        "}"
        ".fx-blob-3 {"
        "  width: 210px;"
        "  height: 210px;"
        "  top: 10px;"
        "  right: 28%;"
        f"  background: {p['c3']};"
        "  animation: fxBlobC 7s ease-in-out infinite alternate;"
        "}"
        ".fx-beam {"
        "  position: absolute;"
        "  top: 0;"
        "  bottom: 0;"
        "  width: 140px;"
        "  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.09), transparent);"
        "  transform: skewX(-20deg);"
        "  animation: fxBeamSweep 5.5s ease-in-out infinite;"
        f"  animation-play-state: {anim_state};"
        "  pointer-events: none;"
        "}"
        ".fx-content {"
        "  position: relative;"
        "  z-index: 2;"
        "  text-align: center;"
        "}"
        ".fx-title {"
        "  font-size: 2.2rem;"
        "  font-weight: 800;"
        "  color: #ffffff;"
        "  letter-spacing: 0.4px;"
        "  margin: 0;"
        "  text-shadow: 0 2px 14px rgba(0, 0, 0, 0.55);"
        "}"
        ".fx-subtitle {"
        "  margin-top: 8px;"
        "  font-size: 1rem;"
        "  color: #e2e8f0;"
        "  opacity: 0.92;"
        "}"
        "@keyframes fxGridMove {"
        "  0% { transform: translate(0px, 0px); }"
        "  100% { transform: translate(36px, 36px); }"
        "}"
        "@keyframes fxBlobA {"
        "  0% { transform: translate(0px, 0px) scale(1); }"
        "  100% { transform: translate(85px, 45px) scale(1.2); }"
        "}"
        "@keyframes fxBlobB {"
        "  0% { transform: translate(0px, 0px) scale(1); }"
        "  100% { transform: translate(-90px, -40px) scale(1.18); }"
        "}"
        "@keyframes fxBlobC {"
        "  0% { transform: translate(0px, 0px) scale(0.95); }"
        "  100% { transform: translate(55px, 35px) scale(1.15); }"
        "}"
        "@keyframes fxBeamSweep {"
        "  0% { left: -25%; }"
        "  100% { left: 120%; }"
        "}"
        "</style>"
        "<div class='fx-stage-wrap'>"
        "  <div class='fx-grid-bg'></div>"
        "  <div class='fx-blob fx-blob-1'></div>"
        "  <div class='fx-blob fx-blob-2'></div>"
        "  <div class='fx-blob fx-blob-3'></div>"
        "  <div class='fx-beam'></div>"
        "  <div class='fx-content'>"
        "    <div class='fx-title'>🤖 AI Recruitment Intelligence Platform</div>"
        "    <div class='fx-subtitle'>Powered by Multi-Agent AI • Resume Parsing • Skill Matching • Ranking • Hiring Decisions</div>"
        "  </div>"
        "</div>"
    )
    st.html(html_block)


def build_pipeline_html(
    active_index: int | None,
    completed_all: bool = False,
    live_candidate: dict | None = None,
    candidate_feed: list[dict] | None = None,
) -> str:
    """Build animated HTML for the 5-stage multi-agent pipeline with live candidate & score updates."""
    cards = []
    for idx, (_, label, desc) in enumerate(PIPELINE_STAGES):
        if completed_all:
            state_cls = "pipe-node--done"
            badge_text = "✓ READY"
        elif active_index is None:
            state_cls = "pipe-node--idle"
            badge_text = "STANDBY"
        elif idx < active_index:
            state_cls = "pipe-node--done"
            badge_text = "✓ DONE"
        elif idx == active_index:
            state_cls = "pipe-node--active"
            badge_text = "● RUNNING"
        else:
            state_cls = "pipe-node--idle"
            badge_text = "QUEUED"

        cards.append(
            f"<div class='pipe-node {state_cls}'>"
            f"  <div class='pipe-badge'>{badge_text}</div>"
            f"  <div class='pipe-label'>{label}</div>"
            f"  <div class='pipe-desc'>{desc}</div>"
            f"</div>"
        )
        if idx < len(PIPELINE_STAGES) - 1:
            conn_cls = (
                "pipe-conn--done"
                if (completed_all or (active_index is not None and idx < active_index))
                else ("pipe-conn--active" if (active_index is not None and idx == active_index) else "")
            )
            cards.append(f"<div class='pipe-conn {conn_cls}'>➔</div>")

    feed_items = candidate_feed or []
    chips_html = ""
    for item in feed_items:
        is_latest = bool(live_candidate and item.get("Candidate") == live_candidate.get("Candidate"))
        chip_cls = "pipe-chip pipe-chip--latest" if is_latest else "pipe-chip"
        score_val = item.get("Score", "--")
        cand_name = item.get("Candidate", "Candidate")
        status_val = item.get("Status", "")
        chips_html += (
            f"<span class='{chip_cls}'>"
            f"  <span class='pipe-chip-name'>{cand_name}</span>"
            f"  <span class='pipe-chip-score'>{score_val}/100</span>"
            f"  <span class='pipe-chip-status'>({status_val})</span>"
            f"</span>"
        )

    if live_candidate:
        active_name = live_candidate.get("Candidate", "Evaluating...")
        active_score = live_candidate.get("Score", "--")
        active_status = live_candidate.get("Status", "Processing")
        live_banner = (
            "<div class='pipe-live-bar'>"
            "  <div class='pipe-live-left'>"
            "    <span class='pipe-live-dot'></span>"
            "    <span class='pipe-live-label'>ACTIVE CANDIDATE STREAM:</span>"
            f"    <span class='pipe-live-cand'>{active_name}</span>"
            f"    <span class='pipe-live-badge'>{active_status}</span>"
            "  </div>"
            f"  <div class='pipe-live-score'>SCORE: {active_score}/100</div>"
            "</div>"
        )
    elif completed_all and feed_items:
        top_item = feed_items[0]
        live_banner = (
            "<div class='pipe-live-bar pipe-live-bar--complete'>"
            "  <div class='pipe-live-left'>"
            "    <span class='pipe-live-label'>TOP RANKED CANDIDATE:</span>"
            f"    <span class='pipe-live-cand'>{top_item.get('Candidate', 'N/A')}</span>"
            f"    <span class='pipe-live-badge'>{top_item.get('Status', '')}</span>"
            "  </div>"
            f"  <div class='pipe-live-score'>SCORE: {top_item.get('Score', '--')}/100</div>"
            "</div>"
        )
    else:
        live_banner = (
            "<div class='pipe-live-bar pipe-live-bar--idle'>"
            "  <span class='pipe-live-label'>CANDIDATE TELEMETRY:</span>"
            "  <span class='pipe-live-muted'>Upload resumes and click Analyze Candidates to watch names &amp; scores update live.</span>"
            "</div>"
        )

    chips_section = (
        f"<div class='pipe-chips-row'>{chips_html}</div>"
        if chips_html
        else ""
    )

    return (
        "<style>"
        ".pipe-shell {"
        "  margin: 12px 0 18px 0;"
        "  padding: 16px;"
        "  border-radius: 14px;"
        "  background: rgba(15, 23, 42, 0.82);"
        "  border: 1px solid rgba(148, 163, 184, 0.24);"
        "  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);"
        "}"
        ".pipe-track {"
        "  display: flex;"
        "  flex-wrap: wrap;"
        "  align-items: center;"
        "  justify-content: space-between;"
        "  gap: 8px;"
        "}"
        ".pipe-node {"
        "  flex: 1 1 145px;"
        "  min-width: 135px;"
        "  padding: 12px 12px;"
        "  border-radius: 12px;"
        "  border: 1px solid rgba(148, 163, 184, 0.22);"
        "  background: rgba(30, 41, 59, 0.55);"
        "  transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;"
        "}"
        ".pipe-node--idle {"
        "  opacity: 0.72;"
        "}"
        ".pipe-node--done {"
        "  border-color: rgba(16, 185, 129, 0.55);"
        "  background: rgba(6, 78, 59, 0.35);"
        "  opacity: 0.96;"
        "}"
        ".pipe-node--active {"
        "  opacity: 1;"
        "  transform: translateY(-3px) scale(1.02);"
        "  border-color: #38bdf8;"
        "  background: linear-gradient(145deg, rgba(14, 116, 144, 0.48), rgba(88, 28, 135, 0.38));"
        "  animation: pipePulseGlow 1.35s ease-in-out infinite;"
        "}"
        ".pipe-badge {"
        "  display: inline-block;"
        "  font-size: 0.68rem;"
        "  font-weight: 700;"
        "  letter-spacing: 0.8px;"
        "  padding: 2px 7px;"
        "  border-radius: 999px;"
        "  margin-bottom: 6px;"
        "  background: rgba(15, 23, 42, 0.65);"
        "  color: #cbd5e1;"
        "}"
        ".pipe-node--done .pipe-badge {"
        "  color: #6ee7b7;"
        "  background: rgba(16, 185, 129, 0.18);"
        "}"
        ".pipe-node--active .pipe-badge {"
        "  color: #fef08a;"
        "  background: rgba(56, 189, 248, 0.28);"
        "}"
        ".pipe-label {"
        "  font-size: 0.92rem;"
        "  font-weight: 700;"
        "  color: #f8fafc;"
        "  line-height: 1.25;"
        "}"
        ".pipe-desc {"
        "  margin-top: 4px;"
        "  font-size: 0.76rem;"
        "  color: #cbd5e1;"
        "  line-height: 1.25;"
        "}"
        ".pipe-conn {"
        "  font-size: 1.05rem;"
        "  color: rgba(148, 163, 184, 0.45);"
        "  user-select: none;"
        "}"
        ".pipe-conn--done {"
        "  color: #34d399;"
        "}"
        ".pipe-conn--active {"
        "  color: #38bdf8;"
        "  animation: pipeArrowBounce 0.85s ease-in-out infinite alternate;"
        "}"
        ".pipe-live-bar {"
        "  margin-top: 12px;"
        "  padding: 10px 14px;"
        "  border-radius: 10px;"
        "  display: flex;"
        "  flex-wrap: wrap;"
        "  align-items: center;"
        "  justify-content: space-between;"
        "  gap: 8px;"
        "  background: rgba(14, 116, 144, 0.22);"
        "  border: 1px solid rgba(56, 189, 248, 0.45);"
        "}"
        ".pipe-live-bar--complete {"
        "  background: rgba(6, 78, 59, 0.28);"
        "  border-color: rgba(52, 211, 153, 0.45);"
        "}"
        ".pipe-live-bar--idle {"
        "  background: rgba(30, 41, 59, 0.45);"
        "  border-color: rgba(148, 163, 184, 0.2);"
        "}"
        ".pipe-live-left {"
        "  display: flex;"
        "  flex-wrap: wrap;"
        "  align-items: center;"
        "  gap: 8px;"
        "}"
        ".pipe-live-dot {"
        "  width: 9px;"
        "  height: 9px;"
        "  border-radius: 50%;"
        "  background: #38bdf8;"
        "  box-shadow: 0 0 10px #38bdf8;"
        "  animation: pipeDotBlink 1s ease-in-out infinite;"
        "}"
        ".pipe-live-label {"
        "  font-size: 0.74rem;"
        "  font-weight: 800;"
        "  letter-spacing: 0.7px;"
        "  color: #94a3b8;"
        "}"
        ".pipe-live-cand {"
        "  font-size: 0.98rem;"
        "  font-weight: 800;"
        "  color: #ffffff;"
        "}"
        ".pipe-live-badge {"
        "  font-size: 0.72rem;"
        "  font-weight: 700;"
        "  padding: 2px 8px;"
        "  border-radius: 999px;"
        "  background: rgba(245, 197, 24, 0.2);"
        "  color: #fde047;"
        "}"
        ".pipe-live-score {"
        "  font-size: 1rem;"
        "  font-weight: 800;"
        "  color: #38bdf8;"
        "  font-variant-numeric: tabular-nums;"
        "}"
        ".pipe-live-bar--complete .pipe-live-score {"
        "  color: #6ee7b7;"
        "}"
        ".pipe-live-muted {"
        "  font-size: 0.84rem;"
        "  color: #cbd5e1;"
        "}"
        ".pipe-chips-row {"
        "  margin-top: 10px;"
        "  display: flex;"
        "  flex-wrap: wrap;"
        "  gap: 7px;"
        "}"
        ".pipe-chip {"
        "  display: inline-flex;"
        "  align-items: center;"
        "  gap: 6px;"
        "  padding: 5px 10px;"
        "  border-radius: 999px;"
        "  font-size: 0.78rem;"
        "  background: rgba(30, 41, 59, 0.85);"
        "  border: 1px solid rgba(148, 163, 184, 0.28);"
        "  color: #e2e8f0;"
        "}"
        ".pipe-chip--latest {"
        "  border-color: #f5c518;"
        "  background: rgba(120, 53, 15, 0.45);"
        "  box-shadow: 0 0 12px rgba(245, 197, 24, 0.35);"
        "}"
        ".pipe-chip-name {"
        "  font-weight: 700;"
        "}"
        ".pipe-chip-score {"
        "  font-weight: 800;"
        "  color: #38bdf8;"
        "}"
        ".pipe-chip-status {"
        "  font-size: 0.72rem;"
        "  color: #cbd5e1;"
        "}"
        "@keyframes pipePulseGlow {"
        "  0%, 100% { box-shadow: 0 0 12px rgba(56, 189, 248, 0.35), 0 6px 18px rgba(0, 0, 0, 0.4); }"
        "  50% { box-shadow: 0 0 24px rgba(56, 189, 248, 0.78), 0 8px 24px rgba(0, 0, 0, 0.55); }"
        "}"
        "@keyframes pipeArrowBounce {"
        "  0% { transform: translateX(0px); }"
        "  100% { transform: translateX(4px); }"
        "}"
        "@keyframes pipeDotBlink {"
        "  0%, 100% { opacity: 1; transform: scale(1); }"
        "  50% { opacity: 0.4; transform: scale(0.8); }"
        "}"
        "</style>"
        "<div class='pipe-shell'>"
        "  <div class='pipe-track'>"
        + "".join(cards)
        + "  </div>"
        + live_banner
        + chips_section
        + "</div>"
    )


def render_gta_banner(title: str, subtitle: str):
    """Render a GTA-inspired animated banner using Streamlit's st.html."""
    gta_html = (
        "<style>"
        "@import url('https://fonts.googleapis.com/css2?family=Anton&family=Oswald:wght@700&display=swap');"
        "@keyframes gtaBannerSlideIn {"
        "  0% { opacity: 0; transform: scale(0.78) translateY(18px); letter-spacing: 10px; }"
        "  65% { opacity: 1; transform: scale(1.03) translateY(-2px); letter-spacing: 3px; }"
        "  100% { opacity: 1; transform: scale(1) translateY(0); letter-spacing: 2px; }"
        "}"
        "@keyframes gtaGoldGlow {"
        "  0%, 100% { box-shadow: 0 0 12px rgba(245, 197, 24, 0.35), 0 8px 24px rgba(0, 0, 0, 0.65); }"
        "  50% { box-shadow: 0 0 26px rgba(245, 197, 24, 0.75), 0 10px 30px rgba(0, 0, 0, 0.8); }"
        "}"
        ".gta-banner {"
        "  margin: 14px 0 20px 0;"
        "  padding: 20px 24px;"
        "  background: linear-gradient(90deg, rgba(12, 12, 14, 0.96) 0%, rgba(28, 28, 34, 0.94) 50%, rgba(12, 12, 14, 0.96) 100%);"
        "  border-left: 6px solid #f5c518;"
        "  border-right: 6px solid #f5c518;"
        "  border-radius: 10px;"
        "  text-align: center;"
        "  animation: gtaBannerSlideIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) forwards, gtaGoldGlow 2.6s ease-in-out infinite;"
        "}"
        ".gta-banner-title {"
        "  font-family: 'Anton', 'Impact', sans-serif;"
        "  font-size: 2.1rem;"
        "  color: #f5c518;"
        "  text-transform: uppercase;"
        "  line-height: 1.15;"
        "  margin-bottom: 6px;"
        "  text-shadow: -2px -2px 0 #000, 2px -2px 0 #000, -2px 2px 0 #000, 4px 4px 0 #000;"
        "}"
        ".gta-banner-subtitle {"
        "  font-family: 'Oswald', sans-serif;"
        "  font-size: 0.95rem;"
        "  color: #ffffff;"
        "  letter-spacing: 2.5px;"
        "  text-transform: uppercase;"
        "  text-shadow: 2px 2px 0 #000;"
        "}"
        "</style>"
        "<div class='gta-banner'>"
        f"  <div class='gta-banner-title'>{title}</div>"
        f"  <div class='gta-banner-subtitle'>{subtitle}</div>"
        "</div>"
    )
    st.html(gta_html)


def extract_text_from_file(uploaded_file) -> str:
    """Extract text from uploaded TXT or PDF file."""
    filename = uploaded_file.name.lower()
    raw_bytes = uploaded_file.getvalue()

    if filename.endswith(".txt"):
        for encoding in ("utf-8", "latin-1"):
            try:
                return raw_bytes.decode(encoding)
            except UnicodeDecodeError:
                continue
        return raw_bytes.decode("utf-8", errors="ignore")

    if filename.endswith(".pdf"):
        if PdfReader is None:
            st.warning(
                f"Install `pypdf` (`pip install pypdf`) to parse PDF text accurately. "
                f"Using filename/fallback text for {uploaded_file.name}."
            )
            return ""
        try:
            reader = PdfReader(uploaded_file)
            pages_text = [page.extract_text() or "" for page in reader.pages]
            return "\n".join(pages_text)
        except Exception as exc:
            st.warning(f"Could not parse PDF '{uploaded_file.name}': {exc}")
            return ""

    return ""


def infer_candidate_name(filename: str, text: str) -> str:
    """Infer a clean candidate name from the first non-empty resume line or filename."""
    bad_tokens = [
        "resume", "curriculum vitae", "email", "phone", "http", "@",
        "work history", "experience", "summary", "education", "skills", "objective"
    ]
    for line in text.splitlines():
        cleaned = re.sub(r"\s+", " ", line).strip()
        if (
            2 <= len(cleaned) <= 45
            and not any(k in cleaned.lower() for k in bad_tokens)
            and re.fullmatch(r"[A-Za-z .'-]+", cleaned)
        ):
            return cleaned.title()

    base = re.sub(r"\.[^.]+$", "", filename)
    base = re.sub(r"\(\d+\)", "", base)
    base = re.sub(r"[_-]+", " ", base)
    base = re.sub(r"\b(resume|cv|final|updated|v\d+)\b", "", base, flags=re.IGNORECASE)
    base = re.sub(r"\s+", " ", base).strip()
    return base.title() if base else filename


def extract_experience_years(text: str) -> float:
    """Estimate years of experience mentioned in a resume."""
    matches = re.findall(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)", text, flags=re.IGNORECASE)
    values = []
    for m in matches:
        try:
            val = float(m)
            if 0 < val <= 45:
                values.append(val)
        except ValueError:
            pass
    return max(values) if values else 0.5


def format_experience(years: float) -> str:
    if years < 1:
        months = max(1, int(round(years * 12)))
        return f"{months} Months"
    if years.is_integer():
        return f"{int(years)} Years"
    return f"{years:.1f} Years"


def get_target_skills(job_description: str, extra_requirements: str = "") -> list[str]:
    """Build target skill list from JD, extra requirements, and known skills."""
    combined = f"{job_description}\n{extra_requirements}".lower()
    found = set()

    for skill in BASE_SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"
        if re.search(pattern, combined):
            found.add(skill)

    if not found:
        found.update(["python", "sql", "fastapi", "docker", "aws"])

    return sorted(found)


def evaluate_single_file(
    file,
    idx: int,
    target_skills: list[str],
    extra_keywords: list[str],
    boost_factor: float = 1.0,
) -> dict:
    """Evaluate a single uploaded resume into a candidate result dictionary."""
    text = extract_text_from_file(file)
    text_lower = text.lower()
    candidate_name = infer_candidate_name(file.name, text)
    exp_years = extract_experience_years(text)

    matched_skills = [
        s for s in target_skills
        if re.search(r"(?<!\w)" + re.escape(s) + r"(?!\w)", text_lower)
    ]
    missing_skills = [s for s in target_skills if s not in matched_skills]

    match_ratio = len(matched_skills) / max(len(target_skills), 1)
    skills_match_pct = int(round(min(99, max(25, match_ratio * 100))))

    exp_points = min(20.0, exp_years * 5.0)
    extra_hits = sum(1 for kw in extra_keywords if kw in text_lower)
    extra_bonus = min(15.0, extra_hits * 5.0) if extra_keywords else 0.0

    raw_score = (skills_match_pct * 0.75) + exp_points + extra_bonus
    final_score = int(
        round(min(99, max(30, (raw_score * boost_factor) - (idx * 0.25))))
    )

    if final_score >= 85:
        risk_level = "Low"
        status = "Selected"
        decision = "Interview"
    elif final_score >= 72:
        risk_level = "Medium"
        status = "Shortlisted"
        decision = "Interview"
    else:
        risk_level = "High"
        status = "Rejected"
        decision = "Reject"

    missing_display = ", ".join(s.upper() if len(s) <= 4 else s.title() for s in missing_skills)
    if not missing_display:
        missing_display = "None"

    missing_info_notes = []
    if not text.strip():
        missing_info_notes.append(f"Candidate {candidate_name}: Resume text could not be extracted or is empty")
    if exp_years <= 0.5:
        missing_info_notes.append(f"Candidate {candidate_name}: Limited or unspecified years of experience")
    if missing_skills:
        missing_info_notes.append(f"Candidate {candidate_name}: Missing {missing_display}")

    return {
        "File": file.name,
        "Candidate": candidate_name,
        "Score": final_score,
        "Skills Match %": skills_match_pct,
        "Experience": format_experience(exp_years),
        "Exp Years": exp_years,
        "Risk Level": risk_level,
        "Status": status,
        "Decision": decision,
        "Confidence": f"{final_score}%",
        "Missing Skills": missing_display,
        "Missing List": missing_skills,
        "Notes": missing_info_notes,
    }


def deduplicate_and_sort(entries: list[dict]) -> list[dict]:
    """Deduplicate by normalized candidate name (keeping higher score) and sort descending."""
    seen_candidates = {}
    for entry in entries:
        dedup_key = entry["Candidate"].lower()
        if dedup_key in seen_candidates:
            if entry["Score"] > seen_candidates[dedup_key]["Score"]:
                seen_candidates[dedup_key] = entry
        else:
            seen_candidates[dedup_key] = entry

    results = list(seen_candidates.values())
    results.sort(key=lambda x: x["Score"], reverse=True)
    return results


def evaluate_candidates(
    uploaded_files,
    job_description: str,
    extra_requirements: str = "",
    boost_factor: float = 1.0,
) -> list[dict]:
    """Analyze every uploaded resume dynamically against JD and optional updated requirements."""
    target_skills = get_target_skills(job_description, extra_requirements)
    extra_keywords = [
        w.strip().lower()
        for w in re.split(r"[,\n;•|]+", extra_requirements)
        if len(w.strip()) > 2
    ]

    raw_entries = [
        evaluate_single_file(file, idx, target_skills, extra_keywords, boost_factor)
        for idx, file in enumerate(uploaded_files)
    ]
    return deduplicate_and_sort(raw_entries)


def build_interview_questions(top_candidate: dict, target_skills: list[str]) -> list[str]:
    """Generate tailored interview questions based on skill gaps and target skills."""
    focus_skills = top_candidate.get("Missing List") or target_skills[:3]
    questions = []
    for skill in focus_skills[:3]:
        label = skill.upper() if len(skill) <= 4 else skill.title()
        questions.append(
            f"Walk through a real project involving {label} and explain trade-offs or edge cases you handled."
        )

    defaults = [
        "How do you debug production bottlenecks or reliability issues in systems you build?",
        "Describe a challenging technical decision where requirements changed mid-project.",
    ]
    for q in defaults:
        if len(questions) < 5:
            questions.append(q)
    return questions[:5]


def render_results(results: list[dict], job_description: str, extra_requirements: str, reranked: bool = False):
    """Render all dashboards, tables, charts, agent summaries, and questions for N candidates."""
    total_candidates = len(results)
    shortlisted_count = sum(1 for r in results if r["Status"] in ("Selected", "Shortlisted"))
    selected_count = sum(1 for r in results if r["Status"] == "Selected")
    avg_match_rate = int(round(sum(r["Skills Match %"] for r in results) / total_candidates))
    avg_confidence = int(round(sum(r["Score"] for r in results) / total_candidates))

    top = results[0]

    if selected_count > 0 or st.session_state.get("show_gta_preview"):
        render_gta_banner(
            title=f"MISSION PASSED: {top['Candidate']} SELECTED",
            subtitle=f"RESPECT +  |  SCORE {top['Score']}/100  |  {top['Skills Match %']}% SKILL MATCH",
        )

    st.divider()
    st.subheader("📊 Executive Dashboard")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Candidates", str(total_candidates))
    col2.metric("Avg Match Rate", f"{avg_match_rate}%")
    col3.metric("Shortlisted", str(shortlisted_count))
    col4.metric("Selected", str(selected_count))

    if reranked:
        st.subheader("🔄 Updated Top Rankings")
        top_cols = st.columns(min(total_candidates, 4))
        medals = ["🥇", "🥈", "🥉"]
        for i, cand in enumerate(results[: len(top_cols)]):
            prefix = medals[i] if i < len(medals) else f"#{i + 1}"
            top_cols[i].metric(f"{prefix} {cand['Candidate']}", str(cand["Score"]))
        st.success("Ranking dynamically updated using current and updated requirements.")

    st.divider()
    st.subheader("🏆 Candidate Ranking")
    ranking_df = pd.DataFrame(
        [
            {"Rank": idx + 1, "Candidate": r["Candidate"], "Resume File": r["File"], "Score": r["Score"]}
            for idx, r in enumerate(results)
        ]
    )
    st.dataframe(ranking_df, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("📈 Candidate Score Comparison")
    chart_df = pd.DataFrame(
        {"Score": [r["Score"] for r in results]},
        index=[r["Candidate"] for r in results],
    )
    st.bar_chart(chart_df)

    st.divider()
    st.subheader("📋 Candidate Evaluation Table")
    eval_df = pd.DataFrame(
        [
            {
                "Candidate": r["Candidate"],
                "Skills Match %": r["Skills Match %"],
                "Experience": r["Experience"],
                "Risk Level": r["Risk Level"],
                "Status": r["Status"],
            }
            for r in results
        ]
    )
    st.dataframe(eval_df, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("🎯 Skill Gap Analysis")
    gap_df = pd.DataFrame(
        [
            {"Candidate": r["Candidate"], "Missing Skills": r["Missing Skills"]}
            for r in results
        ]
    )
    st.table(gap_df)

    st.divider()
    st.subheader("🤖 AI Hiring Decision Matrix")
    decision_df = pd.DataFrame(
        [
            {
                "Candidate": r["Candidate"],
                "Decision": r["Decision"],
                "Confidence": r["Confidence"],
            }
            for r in results
        ]
    )
    st.table(decision_df)

    st.divider()
    st.subheader("💪 Candidate Strength Meter")
    for r in results:
        st.write(f"**{r['Candidate']}** ({r['Score']}/100)")
        st.progress(max(0, min(100, int(r["Score"]))))

    st.divider()
    st.subheader("📋 Missing Information Detection")
    all_notes = [note for r in results for note in r["Notes"]]
    if all_notes:
        for note in all_notes:
            st.warning(note)
    else:
        st.info("No missing skills or resume gaps detected across uploaded candidates.")

    st.divider()
    st.subheader("🤖 AI Hiring Decision Agent")
    next_step = (
        "Proceed To Technical Interview"
        if top["Decision"] == "Interview"
        else "Hold / Review Additional Applicants"
    )
    st.success(
        f"Recommended Candidate: {top['Candidate']} ({top['Score']}/100)\n\n"
        f"Decision: {next_step}\n\n"
        f"Hiring Confidence Score: {avg_confidence}%"
    )

    st.divider()
    st.subheader("⚠ Risk Analysis Agent")
    risk_lines = [
        f"• {r['Candidate']} ({r['Risk Level']} Risk): "
        + ("No critical skill gaps detected." if r["Missing Skills"] == "None" else f"Missing {r['Missing Skills']}")
        for r in results
    ]
    st.warning("\n\n".join(risk_lines))

    st.divider()
    st.subheader("📈 Hiring Insights")
    insight_lines = [
        f"• {r['Candidate']} scored {r['Score']}/100 ({r['Status']}) with {r['Skills Match %']}% skill match."
        for r in results
    ]
    insight_lines.append(f"• Estimated Hiring Confidence across {total_candidates} candidate(s): {avg_confidence}%")
    st.success("Key Insights:\n\n" + "\n\n".join(insight_lines))

    st.divider()
    st.subheader("🎯 Suggested Interview Questions")
    target_skills = get_target_skills(job_description, extra_requirements)
    questions = build_interview_questions(top, target_skills)
    for idx, q in enumerate(questions, start=1):
        st.write(f"{idx}. {q}")

    st.divider()
    st.subheader("⚙ Multi-Agent Workflow")
    st.code(
        """
Resume (Any Count: PDF / TXT)
    ↓
Parser Agent
    ↓
Skill Matching Agent
    ↓
Ranking Agent
    ↓
Report Agent
    ↓
Hiring Decision Agent
"""
    )


# ==========================
# BACKDROP CONTROLS & ANIMATED HERO STAGE
# ==========================

ctrl_col1, ctrl_col2 = st.columns([2, 1])
with ctrl_col1:
    bg_theme = st.selectbox(
        "✨ Agent Backdrop Animation",
        options=["neural_aurora", "gta_vice_gold", "emerald_matrix"],
        format_func=lambda k: {
            "neural_aurora": "🌌 Neural Aurora & Grid",
            "gta_vice_gold": "🕹️ Gold & Neon Pulse",
            "emerald_matrix": "🟢 Emerald Radar",
        }[k],
    )
with ctrl_col2:
    st.write("")
    st.write("")
    pause_fx = st.toggle("Pause Animation", value=False)

render_animated_agent_stage(theme=bg_theme, pause=pause_fx)

# Live Multi-Agent Pipeline Indicator
pipeline_slot = st.empty()
existing_results = st.session_state.get("results") or []
pipeline_slot.html(
    build_pipeline_html(
        active_index=None,
        completed_all=bool(existing_results),
        live_candidate=None,
        candidate_feed=existing_results,
    )
)

# ==========================
# INPUT SECTION
# ==========================

job_description = st.text_area(
    "📋 Paste Job Description",
    placeholder="Paste required skills, tools, experience level, and role responsibilities...",
)

uploaded_files = st.file_uploader(
    "📂 Upload Candidate Resumes",
    type=["pdf", "txt"],
    accept_multiple_files=True,
)

if uploaded_files:
    st.subheader(f"✅ Uploaded Resumes ({len(uploaded_files)})")
    for file in uploaded_files:
        st.success(f"Resume Loaded: {file.name}")

new_requirements = st.text_area(
    "🔄 Updated Requirements",
    placeholder="Add newly prioritized skills or requirements, then click Re-rank Candidates...",
)

# ==========================
# ANALYSIS & RERANK ACTIONS
# ==========================

col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 1.3])
analyze_clicked = col_btn1.button("🚀 Analyze Candidates")
rerank_clicked = col_btn2.button("🔄 Re-rank Candidates")
preview_gta_clicked = col_btn3.button("🎮 Preview GTA Banner")

if preview_gta_clicked:
    st.session_state["show_gta_preview"] = not st.session_state.get("show_gta_preview", False)

if analyze_clicked:
    if not uploaded_files:
        st.warning("Please upload at least one resume (.pdf or .txt) before analyzing.")
    else:
        status_slot = st.empty()
        target_skills = get_target_skills(job_description, "")
        processed_feed = []

        for idx, file in enumerate(uploaded_files):
            # Stage 0: Parser Agent parses this candidate
            pipeline_slot.html(
                build_pipeline_html(
                    active_index=0,
                    completed_all=False,
                    live_candidate={"Candidate": file.name, "Score": "--", "Status": "Parsing"},
                    candidate_feed=processed_feed,
                )
            )
            status_slot.info(f"📄 Parser Agent: Reading {file.name}...")
            time.sleep(0.28)

            entry = evaluate_single_file(file, idx, target_skills, [], boost_factor=1.0)

            # Stage 1: Skill Matching Agent updates score for this candidate
            pipeline_slot.html(
                build_pipeline_html(
                    active_index=1,
                    completed_all=False,
                    live_candidate=entry,
                    candidate_feed=processed_feed,
                )
            )
            status_slot.info(
                f"🧠 Skill Matching Agent: {entry['Candidate']} → {entry['Skills Match %']}% skill match"
            )
            time.sleep(0.28)

            # Stage 2: Ranking Agent commits candidate name & score into live telemetry
            processed_feed = deduplicate_and_sort(processed_feed + [entry])
            pipeline_slot.html(
                build_pipeline_html(
                    active_index=2,
                    completed_all=False,
                    live_candidate=entry,
                    candidate_feed=processed_feed,
                )
            )
            status_slot.info(
                f"🏆 Ranking Agent: Scored {entry['Candidate']} at {entry['Score']}/100 ({entry['Status']})"
            )
            time.sleep(0.28)

        # Stage 3 & 4: Report Agent & Decision Agent finalize
        pipeline_slot.html(
            build_pipeline_html(
                active_index=3,
                completed_all=False,
                live_candidate=processed_feed[0] if processed_feed else None,
                candidate_feed=processed_feed,
            )
        )
        status_slot.info("📋 Report Agent: Generating gap, experience & risk summaries...")
        time.sleep(0.32)

        pipeline_slot.html(
            build_pipeline_html(
                active_index=4,
                completed_all=False,
                live_candidate=processed_feed[0] if processed_feed else None,
                candidate_feed=processed_feed,
            )
        )
        status_slot.info("🤖 Decision Agent: Finalizing hire status & interview questions...")
        time.sleep(0.32)

        st.session_state["results"] = processed_feed
        st.session_state["reranked"] = False
        pipeline_slot.html(
            build_pipeline_html(
                active_index=None,
                completed_all=True,
                live_candidate=None,
                candidate_feed=processed_feed,
            )
        )
        status_slot.success("✅ Multi-Agent Pipeline Completed — All 5 Agents Ready")

if rerank_clicked:
    if not uploaded_files:
        st.warning("Please upload at least one resume (.pdf or .txt) before re-ranking.")
    else:
        status_slot = st.empty()
        target_skills = get_target_skills(job_description, new_requirements)
        extra_keywords = [
            w.strip().lower()
            for w in re.split(r"[,\n;•|]+", new_requirements)
            if len(w.strip()) > 2
        ]
        boost = 1.03 if new_requirements.strip() else 1.0
        reranked_feed = []

        for idx, file in enumerate(uploaded_files):
            entry = evaluate_single_file(file, idx, target_skills, extra_keywords, boost_factor=boost)
            reranked_feed = deduplicate_and_sort(reranked_feed + [entry])
            pipeline_slot.html(
                build_pipeline_html(
                    active_index=2,
                    completed_all=False,
                    live_candidate=entry,
                    candidate_feed=reranked_feed,
                )
            )
            status_slot.info(
                f"🔄 Re-ranking: {entry['Candidate']} updated to {entry['Score']}/100 ({entry['Status']})"
            )
            time.sleep(0.28)

        st.session_state["results"] = reranked_feed
        st.session_state["reranked"] = True
        pipeline_slot.html(
            build_pipeline_html(
                active_index=None,
                completed_all=True,
                live_candidate=None,
                candidate_feed=reranked_feed,
            )
        )
        status_slot.success("✅ Re-Ranking Completed Across Active Agents")

if "results" in st.session_state and st.session_state["results"]:
    render_results(
        results=st.session_state["results"],
        job_description=job_description,
        extra_requirements=new_requirements,
        reranked=st.session_state.get("reranked", False),
    )
elif st.session_state.get("show_gta_preview"):
    render_gta_banner(
        title="MISSION PASSED: HIRE APPROVED",
        subtitle="RESPECT +  |  MULTI-AGENT RECRUITMENT ENGINE",
    )