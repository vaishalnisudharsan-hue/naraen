# INGRES AI Virtual Assistant (SIH25066)

An AI-driven conversational virtual assistant for **INGRES** (*India-Groundwater Resource Estimation System*, CGWB & IIT Hyderabad, Ministry of Jal Shakti), built specifically for **Researchers** and **Government Officials**.

## Key Features
- **Hybrid AI Engine (Zero-Key Local Mode + Optional Gemini Mode)**
  - Works out-of-the-box with deterministic NL-to-SQL intent/entity extraction + pure-Python **BM25 RAG** over GEC-2015, SoE categorization, Atal Bhujal Yojana, Jal Shakti Abhiyan, NAQUIM, and CGWA NOC documents.
  - Seamlessly upgrades to **Google Gemini** (`google-genai` SDK with automatic Python function calling over verified SQL/RAG tools) when `GEMINI_API_KEY` is configured via `backend/.env` or the UI **Local Engine / Gemini** button.
- **Role-Tailored Analytical Responses**
  - Switch between **Researcher** (BCM/HAM water budgets, natural discharge share, provenance caveats) and **Gov Official** (executive prioritization, CGWA NOC compliance, Atal Bhujal / Jal Shakti policy levers).
- **Rich Visualizations & Reporting**
  - Inline interactive **Recharts** (Bar, Line trend, Donut/Pie), sortable data tables, **CSV Export**, printable PDF reports, **Voice Input** (Web Speech API), and Text-to-Speech read-aloud.
- **India Groundwater Explorer**
  - Interactive state stress grid map (`2020–2025`), category filters, aquifer details, and sub-district unit drill-down.
- **CSV Import for Official INGRES Exports**
  - Download the CSV template and upload real block/taluk/mandal datasets; SoE % and CGWB category are computed automatically.
- **Embeddable Portal Widget Preview**
  - Preview of the assistant embedded as a floating corner widget inside the INGRES web-GIS portal.

## Data Provenance Notice
Every database row and chat citation explicitly distinguishes source provenance:
- **Official CGWB 2024 / 2025 National Totals:** Recharge `448.52 BCM`, Extractable `407.75 BCM`, Extraction `247.22 BCM`, SoE `60.63%`, `6,762` units (`4,946` Safe, `758` Semi-Critical, `201` Critical, `730` Over-Exploited, `127` Saline).
- **State Figures:** Key published 2025 SoE states (Punjab, Rajasthan, Haryana, Tamil Nadu, Karnataka, Gujarat) paired with compiled reference estimates for full 20-state / 2020–2025 coverage.
- **Sub-District Blocks / Taluks / Mandals:** Clearly tagged `illustrative_sample` (replaceable with official INGRES CSV exports via **Import CSV**).

## Quickstart (Local)

### Option A: One-Click Launcher (Windows PowerShell)
```powershell
.\start.ps1
```

### Option B: Manual Setup

**Backend (FastAPI + SQLite)**
```powershell
cd D:\AIGWP\backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
# Optional: copy .env.example to .env and add GEMINI_API_KEY
.\.venv\Scripts\uvicorn app.main:app --reload --port 8000
```

**Frontend (React + Vite + TypeScript + Tailwind)**
```powershell
cd D:\AIGWP\frontend
npm install
npm run dev
```

Open **http://localhost:5173** in your browser.

## Running Tests
```powershell
cd D:\AIGWP\backend
.\.venv\Scripts\pytest -v
```
