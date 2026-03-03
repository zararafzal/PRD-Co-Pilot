import streamlit as st
import anthropic
import json
import os
import re
from datetime import datetime
from io import BytesIO

# ── Page config ───────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PRD Co-Pilot · AI Product Manager",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

  /* ── Root variables ── */
  :root {
    --bg: #0D1117;
    --surface: #161B22;
    --surface2: #21262D;
    --border: #30363D;
    --accent: #58A6FF;
    --accent-dim: #1F3A5F;
    --green: #3FB950;
    --yellow: #D29922;
    --red: #F85149;
    --muted: #8B949E;
    --text: #E6EDF3;
    --text-dim: #C9D1D9;
  }

  /* ── Global ── */
  html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: var(--bg) !important;
    color: var(--text) !important;
  }

  /* ── Hide Streamlit chrome ── */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding: 2rem 2.5rem 4rem; max-width: 1200px; }

  /* ── Sidebar ── */
  [data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
  }
  [data-testid="stSidebar"] .block-container { padding: 1.5rem 1.2rem; }

  /* ── Top banner ── */
  .top-banner {
    background: linear-gradient(135deg, #161B22 0%, #1F3A5F 50%, #161B22 100%);
    border: 1px solid var(--accent-dim);
    border-radius: 12px;
    padding: 2rem 2.5rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
  }
  .top-banner::before {
    content: "";
    position: absolute;
    top: -50%; left: -20%;
    width: 60%; height: 200%;
    background: radial-gradient(ellipse, rgba(88,166,255,0.06) 0%, transparent 70%);
    pointer-events: none;
  }
  .top-banner h1 {
    font-size: 2rem !important;
    font-weight: 700 !important;
    color: var(--text) !important;
    margin: 0 0 0.3rem !important;
    letter-spacing: -0.5px;
  }
  .top-banner p {
    color: var(--muted) !important;
    font-size: 0.95rem;
    margin: 0;
  }
  .badge {
    display: inline-flex; align-items: center; gap: 5px;
    background: var(--accent-dim); border: 1px solid var(--accent);
    color: var(--accent); font-size: 0.72rem; font-weight: 600;
    padding: 3px 10px; border-radius: 20px; letter-spacing: 0.5px;
    margin-bottom: 0.8rem;
    text-transform: uppercase;
  }

  /* ── Cards ── */
  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1.2rem;
  }
  .card-header {
    display: flex; align-items: center; gap: 10px;
    font-weight: 600; font-size: 0.9rem;
    color: var(--text); margin-bottom: 1rem;
    padding-bottom: 0.8rem;
    border-bottom: 1px solid var(--border);
  }
  .card-icon { font-size: 1rem; }

  /* ── Section titles in PRD ── */
  .section-title {
    font-size: 0.75rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: 1.2px;
    color: var(--accent); margin-bottom: 0.8rem;
    display: flex; align-items: center; gap: 8px;
  }
  .section-title::after {
    content: ""; flex: 1;
    height: 1px; background: var(--border);
  }

  /* ── Pill tags ── */
  .pill {
    display: inline-block;
    padding: 2px 10px; border-radius: 20px;
    font-size: 0.75rem; font-weight: 600;
    margin: 2px;
  }
  .pill-blue  { background: var(--accent-dim); color: var(--accent); border: 1px solid var(--accent); }
  .pill-green { background: rgba(63,185,80,0.12); color: var(--green); border: 1px solid var(--green); }
  .pill-yellow{ background: rgba(210,153,34,0.12); color: var(--yellow); border: 1px solid var(--yellow); }
  .pill-red   { background: rgba(248,81,73,0.12); color: var(--red); border: 1px solid var(--red); }
  .pill-muted { background: var(--surface2); color: var(--muted); border: 1px solid var(--border); }

  /* ── User story cards ── */
  .story-card {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
  }
  .story-id {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem; color: var(--muted);
    margin-bottom: 0.4rem;
  }
  .story-text { font-size: 0.87rem; color: var(--text-dim); line-height: 1.6; }
  .story-text strong { color: var(--text); }

  /* ── AC cards ── */
  .ac-card {
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 0.9rem 1.1rem;
    margin-bottom: 0.7rem;
    font-size: 0.84rem;
  }
  .ac-row { display: flex; gap: 8px; margin: 3px 0; align-items: flex-start; }
  .ac-label {
    font-size: 0.7rem; font-weight: 700; letter-spacing: 0.5px;
    padding: 1px 7px; border-radius: 4px; flex-shrink: 0; margin-top: 1px;
  }
  .label-given  { background: rgba(63,185,80,0.15);  color: var(--green); }
  .label-when   { background: rgba(88,166,255,0.15); color: var(--accent); }
  .label-then   { background: rgba(210,153,34,0.15); color: var(--yellow); }

  /* ── Risk row ── */
  .risk-row {
    display: grid; grid-template-columns: 3fr 1fr 3fr;
    gap: 1rem; align-items: start;
    padding: 0.9rem 1.1rem;
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 8px;
    margin-bottom: 0.7rem;
    font-size: 0.85rem;
  }

  /* ── Timeline ── */
  .timeline-item {
    display: flex; gap: 1rem;
    padding: 0.9rem 0;
    border-bottom: 1px solid var(--border);
  }
  .timeline-item:last-child { border-bottom: none; }
  .tl-dot {
    width: 10px; height: 10px; border-radius: 50%;
    background: var(--accent); margin-top: 6px; flex-shrink: 0;
  }
  .tl-phase { font-weight: 600; font-size: 0.87rem; }
  .tl-duration { font-size: 0.78rem; color: var(--muted); margin: 2px 0 6px; }
  .tl-del { font-size: 0.82rem; color: var(--text-dim); }

  /* ── Metrics table ── */
  .metric-row {
    display: grid; grid-template-columns: 2fr 1.5fr 1.5fr 2fr;
    gap: 0.8rem; padding: 0.8rem 1rem;
    background: var(--surface2); border: 1px solid var(--border);
    border-radius: 8px; margin-bottom: 0.5rem; font-size: 0.84rem;
  }
  .metric-row.header { background: var(--border); font-weight: 600; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.5px; color: var(--muted); }

  /* ── Persona card ── */
  .persona-card {
    background: var(--surface2); border: 1px solid var(--border);
    border-radius: 10px; padding: 1.1rem 1.3rem; flex: 1; min-width: 200px;
  }
  .persona-name { font-weight: 700; font-size: 0.95rem; color: var(--text); }
  .persona-role { font-size: 0.78rem; color: var(--accent); margin-bottom: 0.7rem; }
  .persona-label { font-size: 0.7rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; color: var(--muted); margin-top: 0.7rem; margin-bottom: 0.2rem; }
  .persona-val { font-size: 0.83rem; color: var(--text-dim); line-height: 1.5; }

  /* ── TLDR box ── */
  .tldr-box {
    background: rgba(88,166,255,0.06);
    border: 1px solid var(--accent-dim);
    border-radius: 8px; padding: 1rem 1.3rem;
    font-size: 0.9rem; color: var(--text-dim);
    line-height: 1.7; margin-bottom: 1.2rem;
  }

  /* ── Inputs ── */
  [data-testid="stTextArea"] textarea,
  [data-testid="stTextInput"] input {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
    font-family: 'Inter', sans-serif !important;
  }
  [data-testid="stTextArea"] textarea:focus,
  [data-testid="stTextInput"] input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(88,166,255,0.15) !important;
  }
  [data-testid="stSelectbox"] > div > div {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
  }
  label, [data-testid="stMarkdown"] p { color: var(--text-dim) !important; }

  /* ── Buttons ── */
  [data-testid="stButton"] > button {
    background: var(--accent) !important;
    color: #0D1117 !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
    font-size: 0.9rem !important;
    padding: 0.55rem 1.4rem !important;
    transition: all 0.2s !important;
  }
  [data-testid="stButton"] > button:hover {
    background: #79B8FF !important;
    transform: translateY(-1px);
  }
  [data-testid="stDownloadButton"] > button {
    background: var(--surface2) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
  }
  [data-testid="stDownloadButton"] > button:hover {
    border-color: var(--accent) !important;
    color: var(--accent) !important;
    background: var(--accent-dim) !important;
  }

  /* ── Spinner ── */
  [data-testid="stSpinner"] { color: var(--accent) !important; }

  /* ── Divider ── */
  hr { border-color: var(--border) !important; margin: 1.5rem 0 !important; }

  /* ── Success/error ── */
  [data-testid="stAlert"] { border-radius: 8px !important; }

  /* ── Sidebar labels ── */
  .sidebar-label {
    font-size: 0.7rem; font-weight: 700; text-transform: uppercase;
    letter-spacing: 1px; color: var(--muted); margin-bottom: 0.4rem;
  }
  .sidebar-tip {
    background: var(--surface2); border: 1px solid var(--border);
    border-radius: 8px; padding: 0.9rem 1rem;
    font-size: 0.8rem; color: var(--muted); line-height: 1.6;
    margin-top: 1.5rem;
  }
  .sidebar-tip strong { color: var(--text-dim); }
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────
PRIORITY_PILL = {
    "High":   '<span class="pill pill-red">High</span>',
    "Medium": '<span class="pill pill-yellow">Medium</span>',
    "Low":    '<span class="pill pill-muted">Low</span>',
}
LIKELIHOOD_PILL = {
    "High":   '<span class="pill pill-red">High</span>',
    "Medium": '<span class="pill pill-yellow">Medium</span>',
    "Low":    '<span class="pill pill-green">Low</span>',
}


def pill(text, style="blue"):
    return f'<span class="pill pill-{style}">{text}</span>'


def prd_to_markdown(prd: dict, brief: str) -> str:
    ts = datetime.now().strftime("%Y-%m-%d")
    lines = [
        f"# PRD: {prd.get('title', 'Untitled')}",
        f"\n**Generated:** {ts}  ",
        f"**Brief:** {brief}  ",
        f"\n---\n",
        f"## TL;DR\n{prd.get('tldr','')}\n",
        f"## Problem Statement\n{prd.get('problemStatement','')}\n",
        "## Goals & OKRs",
    ]
    for g in prd.get("goals", []):
        lines.append(f"- **{g.get('metric')}**: {g.get('target')} by {g.get('timeframe')} ({g.get('type')})")
    lines += ["\n## User Personas"]
    for p in prd.get("userPersonas", []):
        lines.append(f"\n### {p.get('name')} — {p.get('role')}")
        lines.append(f"- **Pain:** {p.get('painPoint')}")
        lines.append(f"- **Gain:** {p.get('gain')}")
    lines += ["\n## User Stories"]
    for s in prd.get("userStories", []):
        lines.append(f"\n**{s.get('id')}** · Priority: {s.get('priority')}")
        lines.append(f"> As a **{s.get('as')}**, I want to **{s.get('iWant')}**, so that **{s.get('soThat')}**.")
    lines += ["\n## Acceptance Criteria"]
    for a in prd.get("acceptanceCriteria", []):
        lines.append(f"\n**{a.get('id')}** (ref: {a.get('storyId')})")
        lines.append(f"- **Given** {a.get('given')}")
        lines.append(f"- **When** {a.get('when')}")
        lines.append(f"- **Then** {a.get('then')}")
    lines += ["\n## Success Metrics"]
    for m in prd.get("successMetrics", []):
        lines.append(f"| {m.get('metric')} | Baseline: {m.get('baseline')} | Target: {m.get('target')} | {m.get('measureBy')} |")
    lines += ["\n## Out of Scope"]
    for o in prd.get("outOfScope", []):
        lines.append(f"- {o}")
    lines += ["\n## Risks"]
    for r in prd.get("risks", []):
        lines.append(f"- **{r.get('risk')}** (Likelihood: {r.get('likelihood')}) — {r.get('mitigation')}")
    lines += ["\n## Open Questions"]
    for q in prd.get("openQuestions", []):
        lines.append(f"- {q}")
    lines += ["\n## Timeline"]
    for t in prd.get("timeline", []):
        lines.append(f"\n**{t.get('phase')}** ({t.get('duration')})")
        for d in t.get("deliverables", []):
            lines.append(f"  - {d}")
    lines.append("\n\n---\n*Generated by PRD Co-Pilot · Powered by Claude AI*")
    return "\n".join(lines)



# ── PDF generation ───────────────────────────────────────────────────────
def prd_to_pdf(prd: dict, brief: str) -> bytes:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    )
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY

    NAVY    = colors.HexColor("#0D1117")
    BLUE    = colors.HexColor("#58A6FF")
    BLUE_DIM= colors.HexColor("#1F3A5F")
    GREEN   = colors.HexColor("#3FB950")
    YELLOW  = colors.HexColor("#D29922")
    RED     = colors.HexColor("#F85149")
    BORDER  = colors.HexColor("#30363D")
    TEXT    = colors.HexColor("#E6EDF3")
    MUTED   = colors.HexColor("#8B949E")
    TEXTDIM = colors.HexColor("#C9D1D9")

    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=18*mm, rightMargin=18*mm,
        topMargin=16*mm, bottomMargin=18*mm,
    )
    W = doc.width

    def ps(name, **kw):
        d = dict(fontName="Helvetica", fontSize=9, leading=14, textColor=TEXTDIM)
        d.update(kw)
        return ParagraphStyle(name, **d)

    S = {
        "title":  ps("ti", fontName="Helvetica-Bold", fontSize=20, leading=26, textColor=TEXT),
        "tldr":   ps("tl", fontSize=9.5, leading=15, textColor=TEXTDIM, alignment=TA_JUSTIFY),
        "sec":    ps("sc", fontName="Helvetica-Bold", fontSize=7.5, leading=10, textColor=BLUE, spaceBefore=12, spaceAfter=3),
        "body":   ps("bd", alignment=TA_JUSTIFY),
        "bold":   ps("bl", fontName="Helvetica-Bold", textColor=TEXT),
        "mono":   ps("mn", fontName="Courier", fontSize=7.5, leading=11, textColor=MUTED),
        "label":  ps("lb", fontName="Helvetica-Bold", fontSize=7, leading=9, textColor=MUTED),
        "bullet": ps("bu", leftIndent=10, firstLineIndent=-10),
        "footer": ps("ft", fontSize=7.5, textColor=MUTED, alignment=TA_CENTER),
        "meta":   ps("me", fontSize=8, textColor=MUTED),
        "green":  ps("gr", fontName="Helvetica-Bold", fontSize=9, leading=14, textColor=GREEN),
        "q":      ps("qp", fontSize=9, leading=14, textColor=TEXTDIM),
    }

    PRIO_BG = {"High": "#3A1010", "Medium": "#3A2E0A", "Low": "#0A1A0A"}
    PRIO_FG = {"High": "#F85149", "Medium": "#D29922", "Low": "#3FB950"}

    def section(title):
        return [
            Paragraph(title.upper(), S["sec"]),
            HRFlowable(width=W, thickness=0.5, color=BORDER, spaceAfter=5),
        ]

    def bullet_p(text):
        return Paragraph(f"<font color='#58A6FF'>&#x25B8;</font>  {text}", S["bullet"])

    def pill_p(text, bg, fg):
        st = ParagraphStyle("pl", fontName="Helvetica-Bold", fontSize=7, leading=9,
                            textColor=colors.HexColor(fg),
                            backColor=colors.HexColor(bg),
                            borderPadding=(2,5,2,5))
        return Paragraph(text, st)

    def bg_tbl(data, col_widths, row_colors=None, left_stripe=False):
        rc = row_colors or [colors.HexColor("#161B22"), colors.HexColor("#1A1F28")]
        ts = [
            ("ROWBACKGROUNDS", (0,1),(-1,-1), rc),
            ("BACKGROUND",     (0,0),(-1,0),  colors.HexColor("#21262D")),
            ("GRID",           (0,0),(-1,-1), 0.3, BORDER),
            ("LEFTPADDING",    (0,0),(-1,-1), 7),
            ("RIGHTPADDING",   (0,0),(-1,-1), 7),
            ("TOPPADDING",     (0,0),(-1,-1), 5),
            ("BOTTOMPADDING",  (0,0),(-1,-1), 5),
            ("VALIGN",         (0,0),(-1,-1), "TOP"),
        ]
        if left_stripe:
            ts.append(("LINEAFTER", (0,0),(0,-1), 1.5, BLUE))
        t = Table(data, colWidths=col_widths)
        t.setStyle(TableStyle(ts))
        return t

    story = []
    ts_str = datetime.now().strftime("%d %B %Y")

    # Cover
    cov = Table(
        [[Paragraph(prd.get("title","Untitled PRD"), S["title"]),
          Paragraph(f"Generated: {ts_str}", S["meta"])]],
        colWidths=[W*0.72, W*0.28]
    )
    cov.setStyle(TableStyle([
        ("VALIGN",(0,0),(-1,-1),"BOTTOM"),
        ("LEFTPADDING",(0,0),(-1,-1),0),
        ("RIGHTPADDING",(0,0),(-1,-1),0),
        ("TOPPADDING",(0,0),(-1,-1),0),
        ("BOTTOMPADDING",(0,0),(-1,-1),4),
        ("ALIGN",(1,0),(1,-1),"RIGHT"),
    ]))
    story += [cov, HRFlowable(width=W, thickness=1.5, color=BLUE, spaceAfter=8)]

    # TL;DR
    story += section("TL;DR")
    tldr_wrap = Table(
        [[Paragraph(prd.get("tldr",""), S["tldr"])]],
        colWidths=[W]
    )
    tldr_wrap.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(0,0),colors.HexColor("#1F3A5F")),
        ("LEFTPADDING",(0,0),(0,0),10),("RIGHTPADDING",(0,0),(0,0),10),
        ("TOPPADDING",(0,0),(0,0),8),("BOTTOMPADDING",(0,0),(0,0),8),
    ]))
    story += [tldr_wrap, Spacer(1,8)]

    # Problem Statement
    story += section("Problem Statement")
    for para in prd.get("problemStatement","").split("\n"):
        if para.strip():
            story += [Paragraph(para.strip(), S["body"]), Spacer(1,4)]

    # Goals
    story += section("Goals & OKRs")
    g_rows = [[Paragraph(h, S["label"]) for h in ["TYPE","METRIC","TARGET","TIMEFRAME"]]]
    for g in prd.get("goals",[]):
        g_rows.append([Paragraph(g.get("type",""),S["bold"]), Paragraph(g.get("metric",""),S["body"]),
                       Paragraph(g.get("target",""),S["bold"]), Paragraph(g.get("timeframe",""),S["body"])])
    story += [bg_tbl(g_rows,[W*0.12,W*0.38,W*0.28,W*0.22]), Spacer(1,6)]

    # Personas
    story += section("User Personas")
    for p in prd.get("userPersonas",[]):
        pd_data = [
            [Paragraph(p.get("name",""),S["bold"]), Paragraph(p.get("role",""),S["body"])],
            [Paragraph("Pain Point",S["label"]), Paragraph(p.get("painPoint",""),S["body"])],
            [Paragraph("Gain",S["label"]),       Paragraph(p.get("gain",""),S["body"])],
        ]
        pt = Table(pd_data, colWidths=[W*0.2,W*0.8])
        pt.setStyle(TableStyle([
            ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1F3A5F")),
            ("BACKGROUND",(0,1),(-1,-1),colors.HexColor("#161B22")),
            ("GRID",(0,0),(-1,-1),0.3,BORDER),
            ("LEFTPADDING",(0,0),(-1,-1),8),("TOPPADDING",(0,0),(-1,-1),5),
            ("BOTTOMPADDING",(0,0),(-1,-1),5),("VALIGN",(0,0),(-1,-1),"TOP"),
        ]))
        story += [pt, Spacer(1,5)]

    # User Stories
    story += section("User Stories")
    for s in prd.get("userStories",[]):
        bg = PRIO_BG.get(s.get("priority","Medium"),"#21262D")
        fg = PRIO_FG.get(s.get("priority","Medium"),"#8B949E")
        sd = [[
            Paragraph(s.get("id",""), S["mono"]),
            Paragraph(
                f"As a <b>{s.get('as','')}</b>, I want to <b>{s.get('iWant','')}</b>, "
                f"so that <b>{s.get('soThat','')}</b>.", S["body"]),
            pill_p(s.get("priority",""), bg, fg),
        ]]
        st2 = Table(sd, colWidths=[W*0.1,W*0.78,W*0.12])
        st2.setStyle(TableStyle([
            ("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#161B22")),
            ("LINEAFTER",(0,0),(0,-1),1.5,BLUE),
            ("GRID",(0,0),(-1,-1),0.3,BORDER),
            ("LEFTPADDING",(0,0),(-1,-1),8),("RIGHTPADDING",(0,0),(-1,-1),8),
            ("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7),
            ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
        ]))
        story += [st2, Spacer(1,3)]

    # Acceptance Criteria
    story += section("Acceptance Criteria")
    for a in prd.get("acceptanceCriteria",[]):
        ac_data = [
            [Paragraph(f"{a.get('id','')}  ·  ref: {a.get('storyId','')}", S["mono"]),Paragraph(""),Paragraph("")],
            [Paragraph("GIVEN", ps("gv",fontName="Helvetica-Bold",fontSize=7,textColor=GREEN)),
             Paragraph(a.get("given",""),S["body"]),Paragraph("")],
            [Paragraph("WHEN",  ps("wh",fontName="Helvetica-Bold",fontSize=7,textColor=BLUE)),
             Paragraph(a.get("when",""),S["body"]),Paragraph("")],
            [Paragraph("THEN",  ps("th",fontName="Helvetica-Bold",fontSize=7,textColor=YELLOW)),
             Paragraph(a.get("then",""),S["body"]),Paragraph("")],
        ]
        ac_t = Table(ac_data, colWidths=[W*0.1,W*0.87,W*0.03])
        ac_t.setStyle(TableStyle([
            ("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#161B22")),
            ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#21262D")),
            ("SPAN",(0,0),(-1,0)),
            ("GRID",(0,0),(-1,-1),0.3,BORDER),
            ("LEFTPADDING",(0,0),(-1,-1),8),("TOPPADDING",(0,0),(-1,-1),5),
            ("BOTTOMPADDING",(0,0),(-1,-1),5),("VALIGN",(0,0),(-1,-1),"TOP"),
        ]))
        story += [ac_t, Spacer(1,3)]

    # Success Metrics
    story += section("Success Metrics")
    m_rows = [[Paragraph(h,S["label"]) for h in ["METRIC","BASELINE","TARGET","MEASURED BY"]]]
    for m in prd.get("successMetrics",[]):
        m_rows.append([Paragraph(m.get("metric",""),S["bold"]), Paragraph(m.get("baseline",""),S["body"]),
                       Paragraph(m.get("target",""),S["green"]), Paragraph(m.get("measureBy",""),S["body"])])
    story += [bg_tbl(m_rows,[W*0.22,W*0.22,W*0.18,W*0.38]), Spacer(1,6)]

    # Timeline
    story += section("Delivery Timeline")
    for i,t in enumerate(prd.get("timeline",[])):
        delivs = "  ·  ".join(t.get("deliverables",[]))
        tl_d = [[
            Paragraph(str(i+1), ps("tn",fontName="Helvetica-Bold",fontSize=11,textColor=BLUE,leading=14,alignment=TA_CENTER)),
            Paragraph(t.get("phase",""),S["bold"]),
            Paragraph(t.get("duration",""),S["body"]),
            Paragraph(delivs,S["body"]),
        ]]
        tl_t = Table(tl_d, colWidths=[W*0.06,W*0.22,W*0.14,W*0.58])
        tl_t.setStyle(TableStyle([
            ("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#161B22")),
            ("BACKGROUND",(0,0),(0,-1),colors.HexColor("#1F3A5F")),
            ("GRID",(0,0),(-1,-1),0.3,BORDER),
            ("LEFTPADDING",(0,0),(-1,-1),8),("TOPPADDING",(0,0),(-1,-1),7),
            ("BOTTOMPADDING",(0,0),(-1,-1),7),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
            ("ALIGN",(0,0),(0,-1),"CENTER"),
        ]))
        story += [tl_t, Spacer(1,3)]

    # Risks
    story += section("Risk Register")
    r_rows = [[Paragraph(h,S["label"]) for h in ["RISK","LIKELIHOOD","MITIGATION"]]]
    for r in prd.get("risks",[]):
        bg = PRIO_BG.get(r.get("likelihood","Medium"),"#21262D")
        fg = PRIO_FG.get(r.get("likelihood","Medium"),"#8B949E")
        r_rows.append([Paragraph(r.get("risk",""),S["body"]),
                       pill_p(r.get("likelihood",""),bg,fg),
                       Paragraph(r.get("mitigation",""),S["body"])])
    rt = Table(r_rows, colWidths=[W*0.35,W*0.13,W*0.52])
    rt.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#21262D")),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.HexColor("#161B22"),colors.HexColor("#1A1F28")]),
        ("GRID",(0,0),(-1,-1),0.3,BORDER),
        ("LEFTPADDING",(0,0),(-1,-1),7),("TOPPADDING",(0,0),(-1,-1),5),
        ("BOTTOMPADDING",(0,0),(-1,-1),5),("VALIGN",(0,0),(-1,-1),"TOP"),
        ("ALIGN",(1,0),(1,-1),"CENTER"),
    ]))
    story += [rt, Spacer(1,6)]

    # Out of Scope
    story += section("Out of Scope")
    for o in prd.get("outOfScope",[]): story.append(bullet_p(o))
    story.append(Spacer(1,6))

    # Open Questions
    story += section("Open Questions")
    for i,q in enumerate(prd.get("openQuestions",[])):
        story += [Paragraph(f"<font color='#D29922'><b>Q{i+1}.</b></font>  {q}", S["q"]), Spacer(1,4)]

    # Footer rule
    story += [
        Spacer(1,10),
        HRFlowable(width=W, thickness=0.5, color=BORDER),
        Spacer(1,5),
        Paragraph("Generated by PRD Co-Pilot  ·  Powered by Claude AI  ·  Built by Zarar Afzal", S["footer"]),
    ]

    def on_page(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(colors.HexColor("#0D1117"))
        canvas.rect(0,0,A4[0],A4[1],fill=1,stroke=0)
        canvas.setFillColor(MUTED)
        canvas.setFont("Helvetica",7)
        canvas.drawRightString(A4[0]-18*mm, 9*mm, f"Page {doc.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    return buf.getvalue()

# ── API call ──────────────────────────────────────────────────────────────
def call_claude(brief, product_type, stage, users, tone, api_key):
    client = anthropic.Anthropic(api_key=api_key)

    system = """You are a senior AI Product Manager with 10+ years at top SaaS companies. You write razor-sharp, highly actionable PRDs.

Return ONLY a valid JSON object — no markdown fences, no preamble — with this EXACT structure:
{
  "title": "Feature name (concise, <8 words)",
  "tldr": "One punchy sentence: what this is and why it matters",
  "problemStatement": "2-3 focused paragraphs: the problem, who has it, cost of inaction",
  "goals": [
    {"type": "Primary|Secondary", "metric": "metric name", "target": "specific target", "timeframe": "e.g. Q3 2026"}
  ],
  "userPersonas": [
    {"name": "Name", "role": "Job title/role", "painPoint": "Their #1 pain", "gain": "What they gain"}
  ],
  "userStories": [
    {"id": "US-001", "as": "role", "iWant": "action", "soThat": "outcome", "priority": "High|Medium|Low"}
  ],
  "acceptanceCriteria": [
    {"id": "AC-001", "storyId": "US-001", "given": "context", "when": "user action", "then": "system outcome"}
  ],
  "successMetrics": [
    {"metric": "name", "baseline": "current state", "target": "goal", "measureBy": "how to measure"}
  ],
  "outOfScope": ["item"],
  "risks": [
    {"risk": "risk description", "likelihood": "High|Medium|Low", "mitigation": "mitigation plan"}
  ],
  "openQuestions": ["question"],
  "timeline": [
    {"phase": "Phase name", "duration": "X weeks", "deliverables": ["deliverable"]}
  ]
}

Include: 3-5 goals, 2-3 personas, 5-6 user stories, 5-6 AC, 3-4 metrics, 4-6 OOS, 2-4 risks, 4-6 questions, 3-4 timeline phases. Be specific and concrete."""

    user_msg = f"""Product Brief: {brief}

Config:
- Product Type: {product_type}
- Company Stage: {stage}
- Primary Users: {users}
- Writing Tone: {tone}

Generate a complete, production-ready PRD."""

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4000,
        system=system,
        messages=[{"role": "user", "content": user_msg}],
    )

    raw = message.content[0].text
    raw = re.sub(r"```(?:json)?", "", raw).strip()
    raw = raw.rstrip("`").strip()
    return json.loads(raw)


# ── Sidebar ───────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="margin-bottom:1.5rem;">
      <div style="font-size:1.5rem;font-weight:800;color:#E6EDF3;letter-spacing:-0.5px;">🧠 PRD Co-Pilot</div>
      <div style="font-size:0.78rem;color:#8B949E;margin-top:3px;">Powered by Claude AI</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-label">🔑 Anthropic API Key</div>', unsafe_allow_html=True)
    api_key = st.text_input(
        "", type="password", placeholder="sk-ant-...",
        help="Get your key at console.anthropic.com",
        label_visibility="collapsed"
    )
    if not api_key:
        st.warning("Add your API key to get started.")

    st.markdown("---")
    st.markdown('<div class="sidebar-label">⚙️ Configuration</div>', unsafe_allow_html=True)

    product_type = st.selectbox("Product Type", [
        "SaaS / B2B Platform",
        "Mobile App",
        "AI / ML Feature",
        "Developer Tool / API",
        "eCommerce",
        "EdTech Platform",
        "Internal Tool",
        "Consumer App",
    ])

    stage = st.selectbox("Company Stage", [
        "Early-stage Startup (Seed/Pre-Seed)",
        "Growth Stage (Series A/B)",
        "Scale-up (Series C+)",
        "Enterprise / Public Company",
    ])

    users = st.text_input("Primary Users", placeholder="e.g. Product Managers, SME founders")

    tone = st.selectbox("PRD Tone", [
        "Professional & Concise",
        "Detailed & Technical",
        "Startup / Lean",
        "Enterprise / Formal",
    ])

    st.markdown("""
    <div class="sidebar-tip">
      <strong>💡 Pro Tips</strong><br><br>
      • Be specific in your brief — include the problem, not just the solution<br><br>
      • Mention your key constraint (time, budget, team size)<br><br>
      • Download the PRD as Markdown and paste into Notion or Confluence
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div style="font-size:0.72rem;color:#484F58;text-align:center;">Built by Zarar Afzal · AI Product Manager<br>github.com/zararafzal</div>', unsafe_allow_html=True)


# ── Main ──────────────────────────────────────────────────────────────────
st.markdown("""
<div class="top-banner">
  <div class="badge">⚡ AI-Powered · Claude Sonnet</div>
  <h1>Generative AI PRD Co-Pilot</h1>
  <p>Transform a product brief into a complete, structured Product Requirements Document in seconds — with user stories, acceptance criteria, success metrics, timelines, and risk analysis.</p>
</div>
""", unsafe_allow_html=True)

# Brief input
st.markdown('<div class="section-title">✍️ Product Brief</div>', unsafe_allow_html=True)
brief = st.text_area(
    "",
    placeholder="""Describe what you want to build and why. Be specific.

Example: "We need an AI-powered feature that automatically triages incoming support tickets by urgency and category, routes them to the correct team, and drafts a suggested first response — reducing Tier-1 support resolution time by 40%."

The more context you give, the sharper the PRD.""",
    height=160,
    label_visibility="collapsed"
)

col1, col2, col3 = st.columns([2, 1, 4])
with col1:
    generate_btn = st.button("🚀 Generate PRD", use_container_width=True)
with col2:
    if "prd" in st.session_state:
        pdf_bytes = prd_to_pdf(st.session_state["prd"], st.session_state.get("brief",""))
        st.download_button(
            "⬇️ PDF",
            data=pdf_bytes,
            file_name=f"PRD_{st.session_state['prd'].get('title','').replace(' ','_')}_{datetime.now().strftime('%Y%m%d')}.pdf",
            mime="application/pdf",
            use_container_width=True
        )

# ── Generate ──────────────────────────────────────────────────────────────
if generate_btn:
    if not api_key:
        st.error("⚠️ Please enter your Anthropic API key in the sidebar.")
    elif not brief.strip():
        st.error("⚠️ Please enter a product brief.")
    elif len(brief.strip()) < 30:
        st.error("⚠️ Brief is too short. Add more context for a better PRD.")
    else:
        with st.spinner("🧠 Claude is writing your PRD..."):
            try:
                prd = call_claude(brief, product_type, stage, users, tone, api_key)
                st.session_state["prd"] = prd
                st.session_state["brief"] = brief
                st.rerun()
            except json.JSONDecodeError:
                st.error("❌ Failed to parse response. Try again or simplify your brief.")
            except anthropic.AuthenticationError:
                st.error("❌ Invalid API key. Check your key at console.anthropic.com")
            except anthropic.RateLimitError:
                st.error("❌ Rate limit reached. Wait a moment and try again.")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

# ── Display PRD ───────────────────────────────────────────────────────────
if "prd" in st.session_state:
    prd = st.session_state["prd"]

    st.markdown("---")

    # ── Title & TLDR ──
    st.markdown(f"""
    <div style="margin-bottom:0.5rem;">
      <div style="font-size:1.6rem;font-weight:800;color:#E6EDF3;letter-spacing:-0.5px;">{prd.get('title','')}</div>
      <div style="font-size:0.78rem;color:#8B949E;margin-top:4px;">Generated {datetime.now().strftime("%d %b %Y · %H:%M")}</div>
    </div>
    <div class="tldr-box">💬 <strong>TL;DR:</strong> {prd.get('tldr','')}</div>
    """, unsafe_allow_html=True)

    # ── Problem Statement ──
    st.markdown('<div class="section-title">🔍 Problem Statement</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="card" style="font-size:0.88rem;line-height:1.8;color:#C9D1D9;">{prd.get("problemStatement","").replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)

    # ── Goals & Personas ──
    col_g, col_p = st.columns([1, 1])

    with col_g:
        st.markdown('<div class="section-title">🎯 Goals & OKRs</div>', unsafe_allow_html=True)
        st.markdown('<div class="card">', unsafe_allow_html=True)
        for g in prd.get("goals", []):
            t = "blue" if g.get("type","").lower() == "primary" else "muted"
            st.markdown(f"""
            <div style="padding:0.7rem 0;border-bottom:1px solid var(--border);">
              <div style="display:flex;align-items:center;gap:8px;margin-bottom:4px;">
                {pill(g.get('type',''), t)}
              </div>
              <div style="font-weight:600;font-size:0.88rem;color:#E6EDF3;">{g.get('metric','')}</div>
              <div style="font-size:0.82rem;color:#8B949E;margin-top:2px;">
                🎯 {g.get('target','')} &nbsp;·&nbsp; 📅 {g.get('timeframe','')}
              </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_p:
        st.markdown('<div class="section-title">👤 User Personas</div>', unsafe_allow_html=True)
        for persona in prd.get("userPersonas", []):
            st.markdown(f"""
            <div class="persona-card" style="margin-bottom:0.8rem;">
              <div class="persona-name">{persona.get('name','')}</div>
              <div class="persona-role">{persona.get('role','')}</div>
              <div class="persona-label">Pain Point</div>
              <div class="persona-val">{persona.get('painPoint','')}</div>
              <div class="persona-label">Gain</div>
              <div class="persona-val">{persona.get('gain','')}</div>
            </div>
            """, unsafe_allow_html=True)

    # ── User Stories ──
    st.markdown('<div class="section-title">📖 User Stories</div>', unsafe_allow_html=True)
    stories = prd.get("userStories", [])
    col_a, col_b = st.columns(2)
    for i, s in enumerate(stories):
        col = col_a if i % 2 == 0 else col_b
        with col:
            prio_pill = PRIORITY_PILL.get(s.get("priority", "Medium"), "")
            st.markdown(f"""
            <div class="story-card">
              <div class="story-id">{s.get('id','')} &nbsp;·&nbsp; {prio_pill}</div>
              <div class="story-text">
                As a <strong>{s.get('as','')}</strong>, I want to <strong>{s.get('iWant','')}</strong>,
                so that <strong>{s.get('soThat','')}</strong>.
              </div>
            </div>
            """, unsafe_allow_html=True)

    # ── Acceptance Criteria ──
    st.markdown('<div class="section-title">✅ Acceptance Criteria</div>', unsafe_allow_html=True)
    ac_list = prd.get("acceptanceCriteria", [])
    col_c, col_d = st.columns(2)
    for i, a in enumerate(ac_list):
        col = col_c if i % 2 == 0 else col_d
        with col:
            st.markdown(f"""
            <div class="ac-card">
              <div style="font-size:0.72rem;color:#8B949E;font-family:'JetBrains Mono',monospace;margin-bottom:6px;">
                {a.get('id','')} · ref: {a.get('storyId','')}
              </div>
              <div class="ac-row">
                <span class="ac-label label-given">GIVEN</span>
                <span style="color:#C9D1D9;">{a.get('given','')}</span>
              </div>
              <div class="ac-row">
                <span class="ac-label label-when">WHEN</span>
                <span style="color:#C9D1D9;">{a.get('when','')}</span>
              </div>
              <div class="ac-row">
                <span class="ac-label label-then">THEN</span>
                <span style="color:#C9D1D9;">{a.get('then','')}</span>
              </div>
            </div>
            """, unsafe_allow_html=True)

    # ── Success Metrics ──
    st.markdown('<div class="section-title">📊 Success Metrics</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="metric-row header">
      <div>Metric</div><div>Baseline</div><div>Target</div><div>Measured By</div>
    </div>
    """, unsafe_allow_html=True)
    for m in prd.get("successMetrics", []):
        st.markdown(f"""
        <div class="metric-row">
          <div style="font-weight:600;color:#E6EDF3;">{m.get('metric','')}</div>
          <div style="color:#8B949E;">{m.get('baseline','')}</div>
          <div style="color:#3FB950;font-weight:600;">{m.get('target','')}</div>
          <div style="color:#C9D1D9;">{m.get('measureBy','')}</div>
        </div>
        """, unsafe_allow_html=True)

    # ── Timeline ──
    st.markdown('<div class="section-title">📅 Timeline</div>', unsafe_allow_html=True)
    st.markdown('<div class="card">', unsafe_allow_html=True)
    for t in prd.get("timeline", []):
        deliverables_html = "".join(
            f'<div class="tl-del">· {d}</div>' for d in t.get("deliverables", [])
        )
        st.markdown(f"""
        <div class="timeline-item">
          <div class="tl-dot"></div>
          <div>
            <div class="tl-phase">{t.get('phase','')}</div>
            <div class="tl-duration">⏱ {t.get('duration','')}</div>
            {deliverables_html}
          </div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Risks & OOS ──
    col_r, col_o = st.columns([3, 2])

    with col_r:
        st.markdown('<div class="section-title">⚠️ Risks</div>', unsafe_allow_html=True)
        for r in prd.get("risks", []):
            lik_pill = LIKELIHOOD_PILL.get(r.get("likelihood", "Medium"), "")
            st.markdown(f"""
            <div class="risk-row">
              <div>
                <div style="font-weight:600;font-size:0.85rem;color:#E6EDF3;margin-bottom:4px;">{r.get('risk','')}</div>
              </div>
              <div>{lik_pill}</div>
              <div style="color:#8B949E;font-size:0.83rem;">{r.get('mitigation','')}</div>
            </div>
            """, unsafe_allow_html=True)

    with col_o:
        st.markdown('<div class="section-title">🚫 Out of Scope</div>', unsafe_allow_html=True)
        st.markdown('<div class="card">', unsafe_allow_html=True)
        for o in prd.get("outOfScope", []):
            st.markdown(f'<div style="padding:5px 0;border-bottom:1px solid var(--border);font-size:0.84rem;color:#C9D1D9;">✗ &nbsp;{o}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Open Questions ──
    st.markdown('<div class="section-title">❓ Open Questions</div>', unsafe_allow_html=True)
    qs = prd.get("openQuestions", [])
    cols = st.columns(2)
    for i, q in enumerate(qs):
        with cols[i % 2]:
            st.markdown(f"""
            <div style="background:var(--surface2);border:1px solid var(--border);border-radius:8px;
                        padding:0.8rem 1rem;margin-bottom:0.6rem;font-size:0.84rem;color:#C9D1D9;">
              <span style="color:#D29922;font-weight:700;">Q{i+1}.</span> {q}
            </div>
            """, unsafe_allow_html=True)

    # ── Download again at bottom ──
    st.markdown("---")
    c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
    with c1:
        pdf_out = prd_to_pdf(prd, st.session_state.get("brief",""))
        st.download_button(
            "⬇️ Download as PDF",
            data=pdf_out,
            file_name=f"PRD_{prd.get('title','').replace(' ','_')}.pdf",
            mime="application/pdf",
            use_container_width=True
        )
    with c2:
        md_out = prd_to_markdown(prd, st.session_state.get("brief",""))
        st.download_button(
            "⬇️ Download as Markdown",
            data=md_out.encode(),
            file_name=f"PRD_{prd.get('title','').replace(' ','_')}.md",
            mime="text/markdown",
            use_container_width=True
        )
    with c3:
        if st.button("🔄 Generate New PRD", use_container_width=True):
            del st.session_state["prd"]
            st.rerun()

# ── Empty state ───────────────────────────────────────────────────────────
else:
    st.markdown("""
    <div style="text-align:center;padding:4rem 2rem;color:#484F58;">
      <div style="font-size:3rem;margin-bottom:1rem;">📋</div>
      <div style="font-size:1rem;font-weight:600;color:#8B949E;margin-bottom:0.5rem;">Your PRD will appear here</div>
      <div style="font-size:0.85rem;">Enter a brief in the box above and click Generate PRD</div>
    </div>
    """, unsafe_allow_html=True)
