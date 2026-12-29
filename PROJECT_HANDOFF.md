# PROJECT HANDOFF — INGRES AI Virtual Assistant (SIH25066)

> **Purpose:** This document gives a new Antigravity chat opened in `D:\AIGWP` full context on everything built so far, user decisions, architecture, exact file layout, known caveats, and the exact next steps to install, test, verify, and run the project.

---

## 1. Project Goal & Domain
- **Problem Statement:** SIH25066 — *Development of an AI-driven ChatBOT for INGRES as a virtual assistant*
- **Domain:** **INGRES** (*India-Groundwater Resource Estimation System*), jointly developed by the **Central Ground Water Board (CGWB)** and **IIT Hyderabad** under the **Ministry of Jal Shakti**.
- **Workspace Location:** `D:\AIGWP` *(originally started in `c:\Users\Sudharsan.S\Desktop\AIGWP`, then moved by the user to `D:\AIGWP` mid-session).*

---

## 2. Locked User Decisions
The user explicitly answered all planning questions with these requirements:
1. **Language:** **English only** (no multilingual dictionaries, translation layer, or language picker).
2. **AI Engine:** **Optional Google Gemini API key** supported (via `google-genai` SDK + automatic Python function calling over verified SQL/RAG tools), with seamless zero-key **Local Analytical Mode** fallback (deterministic NL-to-SQL + pure-Python BM25 RAG) so the app works immediately even without a key.
3. **Target Audience / Roles:** **Researchers and Government Officials only** (role switcher: `researcher` vs. `government` — NO farmer/citizen mode and NO JWT login screens).
4. **Deployment:** **Build locally first**; defer Docker / cloud deployment files until later.

---

## 3. Current Status Summary
- **All application source files, tests, launcher script, and README have been written inside `D:\AIGWP`.**
- **NOT yet executed:** `pip install`, `pytest`, `npm install`, `npm run build`, server startup, or live browser verification.
  - *Reason:* The previous Antigravity chat session's terminal cwd was locked to the deleted `c:\Users\Sudharsan.S\Desktop\AIGWP` folder, so `run_command` failed with `no such directory` before executing PowerShell.
  - **First task for the new chat:** Install backend & frontend dependencies in `D:\AIGWP`, run `pytest` and `npm run build`, fix any runtime/type/build issues if found, start both servers, and verify the live UI in the browser!

---

## 4. Exact File Structure in `D:\AIGWP`

```
D:\AIGWP\
├── PROJECT_HANDOFF.md                 # This handoff document
├── README.md                          # User documentation & quickstart
├── start.ps1                          # One-click Windows PowerShell launcher
├── backend\
│   ├── requirements.txt               # FastAPI, uvicorn, pydantic, python-dotenv, python-multipart, google-genai, pytest, httpx
│   ├── .env.example                   # GEMINI_API_KEY, GEMINI_MODEL=gemini-2.5-flash, DB_PATH, CORS_ORIGINS
│   ├── app\
│   │   ├── __init__.py
│   │   ├── config.py                  # Settings loader (.env + in-memory runtime Gemini API key override)
│   │   ├── db.py                      # SQLite schema (WAL mode), session helpers, classify_soe()
│   │   ├── schemas.py                 # Pydantic models (ChatRequest/Response, ChartSpec, TableSpec, Citation, GeminiKeyRequest)
│   │   ├── seed_data.py               # Idempotent DB seed: 2020–2025 national, 20 states, ~100 sub-district units
│   │   ├── kb_corpus.py               # Curated CGWB/INGRES docs (GEC-2015, SoE rules, Atal Bhujal, Jal Shakti, NAQUIM, CGWA NOC)
│   │   ├── rag.py                     # Pure-Python BM25 retriever (zero PyTorch/model download)
│   │   ├── tools.py                   # 8 shared verified SQL + RAG functions (used by BOTH Local Engine & Gemini tool calling)
│   │   ├── nlp_engine.py              # Deterministic intent/entity parser (10 intents, state aliases, pronoun context carryover)
│   │   ├── gemini_provider.py         # Optional google-genai client with automatic Python function calling
│   │   ├── orchestrator.py            # Hybrid router, inline chart/table/citation/follow-up builder, role-tailored notes
│   │   └── main.py                    # FastAPI app, lifespan DB init+seed, CORS, all REST endpoints
│   └── tests\
│       ├── __init__.py
│       └── test_api_and_nlp.py        # Pytest suite (health, official 2025 totals, roles, carryover, compare, rank, blocks, RAG, CSV import/export)
└── frontend\
    ├── index.html                     # Google Fonts (Inter, Plus Jakarta Sans) + title
    ├── package.json                   # React 18, Vite 6, TypeScript 5.6, Tailwind 3.4, Recharts 2.15, Lucide
    ├── vite.config.ts                 # Dev server on :5173 proxying /api -> http://127.0.0.1:8000
    ├── tsconfig.json
    ├── postcss.config.js
    ├── tailwind.config.js             # Custom "jal" teal/ocean palette
    └── src\
        ├── main.tsx
        ├── index.css                  # Tailwind + print styles + slim scrollbar
        ├── types.ts                   # Shared TypeScript interfaces matching backend schemas
        ├── api.ts                     # Typed fetch wrappers + categoryStyle() helper
        ├── App.tsx                    # Root shell: tabs, role switcher, chat state, modals
        └── components\
            ├── Header.tsx             # Brand, 4 tabs, Researcher/Gov Official switcher, Local/Gemini button, Import CSV
            ├── ChatPanel.tsx          # Role-specific starter prompts, message list, voice+text input, clear button
            ├── MessageBubble.tsx      # Custom Markdown renderer, KPI strip, inline charts/table, citations, TTS/Copy/Print, follow-ups
            ├── InlineChart.tsx        # Recharts dynamic renderer (bar, line, pie, stacked_bar)
            ├── VoiceButton.tsx        # Web Speech API STT (en-IN)
            ├── ExplorerView.tsx       # National KPIs, stylized SVG India state grid map, year selector, state drawer, sortable table
            ├── KnowledgeView.tsx      # Interactive SoE calculator, CGWB thresholds reference, searchable BM25 corpus
            ├── FloatingWidget.tsx     # Simulated INGRES web-GIS portal with embeddable corner chatbot widget
            ├── ImportModal.tsx        # CSV template download + upload modal for official INGRES exports
            └── GeminiSettingsModal.tsx# Runtime Gemini API key & model modal (in-memory only on localhost)
```

---

## 5. Architecture & Key Technical Details

### Backend REST API (`http://127.0.0.1:8000`)
| Endpoint | Purpose |
|---|---|
| `GET /api/health` | Status, `engine_mode` (`local` / `gemini`), model name, DB counts |
| `POST /api/config/gemini` | Set/clear runtime Gemini API key & model (in-memory only; `.env` persists) |
| `POST /api/chat` | Main chat endpoint (`message`, `session_id`, `user_role`) → narrative, `charts[]`, `table`, `citations[]`, `follow_ups[]`, `metrics`, `provenance` |
| `GET /api/history/{session_id}` | Fetch saved SQLite chat history |
| `DELETE /api/history/{session_id}` | Clear session |
| `GET /api/overview?year=2025` | National KPI summary + 2020–2025 history |
| `GET /api/states?year=2025&region=&category=` | State assessments sorted by SoE % |
| `GET /api/states/{state_name}?year=2025` | Detailed state profile, trend & child block units |
| `GET /api/units?state=&district=&category=&search=` | Sub-district block/taluk/mandal records |
| `GET /api/knowledge?q=` | Browse/BM25 search curated CGWB docs |
| `GET /api/export/csv?dataset=states|units&...` | Download filtered CSV |
| `GET /api/export/template` | Download CSV import schema template |
| `POST /api/import/csv` | Validate, auto-compute SoE % & category, and upsert rows as `user_imported` |

### Hybrid AI Mode
- **Local Mode (default when `GEMINI_API_KEY` is blank):** `nlp_engine.py` parses 10 intents (`greeting_help`, `national_overview`, `state_status`, `compare_states`, `trend_analysis`, `ranking`, `block_query`, `conservation_advice`, `policy_methodology`, `fallback_rag`), carries over `last_state` from SQLite session history for pronoun follow-ups, runs parameterized SQL + BM25 RAG via `tools.py`, and returns deterministic grounded responses + charts + tables.
- **Gemini Mode (when `GEMINI_API_KEY` is set in `backend/.env` or via UI modal):** Calls `genai.Client(api_key=...).models.generate_content(model=..., contents=..., config=types.GenerateContentConfig(system_instruction=..., tools=GEMINI_TOOLS, temperature=0.2))` with **automatic Python function calling**, keeping the verified local charts/tables/citations attached. Falls back cleanly to Local Mode on any API error.

---

## 6. Data Provenance (Honesty & Accuracy)
- **Official CGWB 2025 National Totals (PIB / Ministry of Jal Shakti):**
  - Recharge: `448.52 BCM` · Extractable: `407.75 BCM` · Extraction: `247.22 BCM` · SoE: `60.63%`
  - Units (`6,762`): Safe `4,946`, Semi-Critical `758`, Critical `201`, Over-Exploited `730`, Saline `127`
- **Official CGWB 2024 National Totals:**
  - Recharge: `446.90 BCM` · Extractable: `406.19 BCM` · Extraction: `245.64 BCM` · SoE: `60.47%`
  - Units (`6,746`): Safe `4,951`, Semi-Critical `711`, Critical `206`, Over-Exploited `751`, Saline `127`
- **State Rows (20 states, 2020–2025):**
  - Key reported 2025 SoE states tagged `cgwb_2025_reported_soe` (Punjab ~156.3%, Rajasthan ~147.1%, Haryana ~136.8%, Tamil Nadu ~73.5%, Karnataka ~66.5%, Gujarat ~56.1%).
  - Remaining state sub-metrics and historical series are tagged `compiled_estimate` / `compiled_trend`.
- **Sub-District Rows (Blocks / Taluks / Mandals):**
  - Seeded records (~100 rows in HAM) are explicitly tagged `illustrative_sample` and can be replaced anytime with official INGRES CSV exports via **Import CSV**.

---

## 7. Known Minor Notes to Check During Verification
- In `seed_data.py`, Punjab 2025 uses `extraction_bcm=27.64` / `extractable_bcm=17.68` → computed SoE `156.33%`, while the label mentions reported `156.36%` (minor rounding difference; fine to align `extraction_bcm=27.644` if desired).
- In `config.py`, `GEMINI_MODEL` defaults to `gemini-2.5-flash` (also editable in `.env` or UI modal). Confirm it works with the user's Gemini API key once provided.
- `start.ps1` auto-creates `backend\.venv`, installs Python & npm packages, and launches both servers in separate PowerShell windows.
- Check whether `google-genai` installs cleanly alongside `httpx`/`pydantic` in Python 3.12 (Node `22.15.1` and Python `3.12` were already confirmed installed on the machine; Docker is not installed).

---

## 8. Exact Next Steps for the New Antigravity Chat
1. **Install backend dependencies & run pytest:**
   ```powershell
   cd D:\AIGWP\backend
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install --upgrade pip
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\pytest -v
   ```
2. **Install frontend dependencies & verify TypeScript + Vite production build:**
   ```powershell
   cd D:\AIGWP\frontend
   npm install
   npm run build
   ```
3. **Fix any errors surfaced by `pytest` or `npm run build`** (re-run until green).
4. **Start both servers** (`uvicorn app.main:app --port 8000` in `backend` and `npm run dev` in `frontend`) and **verify in the browser** (`http://localhost:5173`):
   - AI Assistant tab: test queries (*"India groundwater overview 2025"*, *"Compare Punjab, Haryana and Rajasthan"*, *"Trend of Tamil Nadu from 2020 to 2025"*, *"Show over-exploited blocks in Ludhiana"*, *"Explain GEC-2015 methodology"*), role toggle (`Researcher` ↔ `Gov Official`), charts, CSV export, and voice/copy buttons.
   - India Explorer tab: SVG state grid map, year selector, state detail panel, *"Ask AI about state"* button.
   - Methodology & KB tab: interactive SoE calculator & BM25 search.
   - Portal Widget tab: floating widget open/minimize and send message.
   - Import CSV & Gemini Settings modals.
   - Confirm zero browser console errors.
5. **Optional follow-ups when requested by the user:**
   - Wire up and test a live `GEMINI_API_KEY` in `D:\AIGWP\backend\.env`.
   - Import real CGWB/INGRES CSV exports.
   - Add deployment configs (`Dockerfile`, `docker-compose.yml`, PostgreSQL/PostGIS migration) later.
