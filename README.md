# 🧠 PRD Co-Pilot — Generative AI Product Requirements Document Generator

> **Transform a product brief into a complete, structured PRD in seconds — powered by Claude AI.**

Built by **Zarar Afzal** · AI Product Manager

---

## What It Does

Paste a product brief → get a full PRD with:

- ✅ Problem Statement
- 🎯 Goals & OKRs  
- 👤 User Personas
- 📖 User Stories (As a... I want... So that...)
- ✅ Acceptance Criteria (Given / When / Then)
- 📊 Success Metrics & KPIs
- 📅 Delivery Timeline
- ⚠️ Risk Register
- 🚫 Out of Scope
- ❓ Open Questions
- ⬇️ Download as Markdown (paste into Notion/Confluence)

---

## 🚀 Deploy in 2 Minutes (Free)

### Step 1 — Fork / Clone this repo

```bash
git clone https://github.com/YOUR_USERNAME/prd-copilot
cd prd-copilot
```

### Step 2 — Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/prd-copilot.git
git push -u origin main
```

### Step 3 — Deploy on Streamlit Cloud

1. Go to **[share.streamlit.io](https://share.streamlit.io)**
2. Click **"New app"**
3. Connect your GitHub repo
4. Set **Main file path** → `app.py`
5. Click **"Deploy"**

✅ Your app will be live at: `https://YOUR_USERNAME-prd-copilot.streamlit.app`

---

## 🔑 API Key

This app requires an **Anthropic API key**.

1. Get one free at **[console.anthropic.com](https://console.anthropic.com)**
2. New accounts get $5 free credit (~500 PRDs)
3. Enter the key in the sidebar when using the app

**For Streamlit Cloud (optional — to pre-fill the key):**
- Go to your app → ⋮ Settings → Secrets
- Add:
```toml
ANTHROPIC_API_KEY = "sk-ant-..."
```

---

## 🖥️ Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

---

## Tech Stack

| Layer | Tool |
|---|---|
| UI | Streamlit |
| AI Model | Claude Sonnet (Anthropic) |
| Language | Python 3.10+ |
| Deployment | Streamlit Cloud (free) |

---

## CV / Resume Description

> *"Product-managed and shipped a Generative AI PRD Co-Pilot using Claude Sonnet and Streamlit, enabling PMs to generate complete, structured PRDs — including user stories, acceptance criteria, risk registers, and delivery timelines — from a plain-text brief. Reduces PRD drafting time by ~60%. Live demo available."*

---

*Made with ☕ by Zarar Afzal · [linkedin.com/in/zararafzal](https://linkedin.com/in/zararafzal)*
