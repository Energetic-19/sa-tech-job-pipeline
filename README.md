# 📊 SA Tech Job Market Pipeline & Analytics Dashboard

An end-to-end data engineering pipeline and interactive analytics web application that ingests live South African tech job listings from the **Adzuna REST API**, normalizes locations and required technical skills into **PostgreSQL**, and visualizes hiring demand through **FastAPI** and **React**.

---

## 📸 Dashboard Preview

![SA Tech Job Market Analytics Dashboard](docs/dashboard-overview.png)
*Overview of South African tech hiring demand, remote work share, top requested technical skills, and provincial job distribution.*

![Filtered Job Listings](docs/dashboard-filtered.png)
*Interactive drill-down filtering by technical skill, role category, province, and remote availability.*

---

## ✨ Key Features

* **Automated Paginated Ingestion (`httpx`):** Queries the Adzuna South Africa (`za`) REST API across core engineering and support tracks (*Data Engineer, Python Developer, Software Developer, DevOps Engineer, Technical Support*) with rate-limit pacing and timeout handling.
* **Regex Skill Extraction & Location Normalization:** Parses job titles and descriptions to detect ~20 core technologies (`Python`, `SQL`, `PostgreSQL`, `AWS`, `Azure`, `Docker`, `React`, `Linux`, `REST API`, `CI/CD`, etc.), flags remote roles, and extracts provincial hierarchies.
* **Idempotent PostgreSQL Upserts (`psycopg3`):** Uses transactional `INSERT ... ON CONFLICT (job_id) DO UPDATE` logic so repeated runs refresh `last_seen_at` timestamps without creating duplicate records, while logging execution telemetry to `pipeline_runs`.
* **Analytical SQL Views:** Pre-built PostgreSQL views (`vw_top_skills`, `vw_top_skills_by_category`, `vw_jobs_by_province`) utilizing `JOIN`s, aggregations, and `RANK()` window functions.
* **Interactive Analytics Frontend:** Built with **React + TypeScript + Tailwind CSS + Recharts**, enabling users to filter skill demand by role category, click chart bars to filter live job listings, and toggle remote-only roles.
* **Automated Unit Testing (`pytest`):** Validates regex word-boundary matching, location parsing, and batch deduplication.

---

## 🏗️ Architecture

```text
Adzuna REST API (ZA)
        │
        ▼
Python ETL (`httpx` + `psycopg3`)
        │
        ▼
PostgreSQL 16 (Normalized Tables + Analytical Views)
        │
        ▼
FastAPI Analytics API (`/api/stats`, `/api/skills`, `/api/provinces`, `/api/jobs`)
        │
        ▼
React + TypeScript + Recharts Interactive Dashboard
```

---

## 📂 Project Structure

```text
sa-tech-job-pipeline/
├── docs/                       # Dashboard screenshots
├── docker-compose.yml          # PostgreSQL 16 service definition
├── .env.example                # Environment variable template
├── pyproject.toml              # Pytest configuration
├── requirements.txt            # Python dependencies
├── sql/
│   ├── 01_schema.sql           # Normalized tables, foreign keys & indexes
│   └── 02_analytics_views.sql  # SQL views for skill & provincial analytics
├── src/
│   ├── config.py               # Settings & target skill regex patterns
│   ├── extract.py              # Adzuna API paginated extractor
│   ├── transform.py            # Cleaning, location parsing & skill tagging
│   ├── load.py                 # Transactional psycopg3 upserts & run logging
│   ├── main.py                 # ETL pipeline entrypoint
│   └── api.py                  # FastAPI read-only analytics endpoints
├── frontend/                   # React + TypeScript + Vite + Recharts UI
└── tests/
    └── test_transform.py       # Unit tests for transformation logic
```

---

## 🚀 Quick Start

### 1. Configure Environment & Start PostgreSQL
```bash
cp .env.example .env
# Add your ADZUNA_APP_ID and ADZUNA_APP_KEY to .env
docker compose up -d
```

### 2. Run the ETL Pipeline & Load SQL Views
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python -m src.main
docker exec -i sa_jobs_postgres psql -U pipeline_user -d sa_tech_jobs < sql/02_analytics_views.sql
```

### 3. Launch the Backend API & Frontend Dashboard
```bash
# Terminal 1: FastAPI backend
uvicorn src.api:app --reload --port 8000

# Terminal 2: React frontend
cd frontend && npm install && npm run dev
```
Open `http://localhost:5173` in your browser.

---

## 🧪 Running Tests
```bash
pytest -v
```
