# Buscador de Licitaciones MVP (Tender Search Engine)

A complete, enterprise-grade minimal viable product designed to automatically extract, filter, and manage public tech tenders and technological opportunities from the Spanish Government (Plataforma de Contratación del Sector Público).

## 🏢 Business Context & Value
Consultancy firms and B2B tech agencies spend hundreds of hours manually browsing public domains to find viable tenders (Cloud migrations, Software development, Data platforms). This MVP acts as a **smart crawler and lead manager**:
1. **Automated Scraping:** Connects seamlessly to official Atom feeds.
2. **Smart Filtering:** Bypasses generic tenders and strictly filters for 20+ IT-related keywords (AWS, Cloud, Software, Data, etc.) normalizing accents and text.
3. **Optimized Tracking:** A responsive Kanban board lets managers visually track the status of opportunities (Pending, Contacted, Rejected, Closed).

## 🛠️ Tech Stack & Architecture

This project is built applying strict **Clean Architecture / Hexagonal Architecture** principles on the backend to separate the core business rules from external technologies.

### Backend (Python)
- **Framework:** FastAPI (High performance, async, auto-documented API).
- **Core Design:** Hexagonal Architecture (Domain Entities -> Application Use Cases -> Infrastructure Adapters).
- **Database:** SQLite (Embedded, simple for MVP) with parameterized `sqlite3` execution to avoid injections.
- **Scraping:** `requests` (with User-Agent spoofing to bypass blocks) and `feedparser`.
- **Testing:** Comprehensive test suite with `pytest` (mocked unit tests and complete integration tests).

### Frontend (Vue.js)
- **Framework:** Vue 3 (Composition API, `<script setup>`) + TypeScript.
- **Styling:** Tailwind CSS (Strict Enterprise Blue/Slate palette, minimalist design).
- **State Management:** Reactive composables (`useLeads.ts`) replacing Vuex/Pinia for a lighter bundle.
- **Advanced UX:** Real-time search/filtering in client, pagination, optimistic UI updates, and detailed modal overlays.
- **Testing:** `vitest` for component and composable testing.

### DevOps
- **Containerization:** Docker & Docker Compose.
- **Reverse Proxy:** Nginx caching and serving the built frontend.

---

## 🚀 How to Run the Project

The easiest way to launch the entire stack (Database, Backend API, Frontend UI, Nginx) is via Docker Compose.

### Option 1: Docker (Recommended)
1. Clone the repository.
2. Make sure you have Docker daemon running.
3. Execute the following command from the root folder:
   ```bash
   docker-compose up -d --build
   ```
4. Access the Enterprise Dashboard: **http://localhost**
5. Verify the API Docs (Swagger): **http://localhost:8000/docs**

### Option 2: Local Development (Manual Configuration)

**Running the Backend:**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API runs on `http://localhost:8000`

**Running the Frontend:**
```bash
cd frontend
npm install
npm run dev
```
UI runs on `http://localhost:5173`

---

## 🏗️ Project Structure
```text
tender-search-engine-mvp/
├── backend/
│   ├── app/
│   │   ├── domain/               # Pure Python entities & interfaces
│   │   ├── application/          # Orchestrated Use Cases (GetLeads, ExtractFeed...)
│   │   └── infrastructure/       # SQLite Adapters, Web Scraper, FastAPI Routes
│   ├── tests/                    # Pytest Suite (100% Passing)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/           # KanbanBoard, LeadCard (Tailwind UI)
│   │   ├── composables/          # Reactive logic & State (useLeads)
│   │   └── services/             # fetch-based typed API calls
│   ├── tests/                    # Vitest Suite
│   └── tailwind.config.ts
└── docker-compose.yml            # Multi-container orchestration
```

## 🧪 Testing

To ensure reliability, the application includes a full test suite.

**Backend tests:**
```bash
cd backend
source .venv/bin/activate
python -m pytest tests/ -v
```

**Frontend tests:**
```bash
cd frontend
npm run test
```

## 🛡️ Key Features

- **Evading Scraping Blocks:** Uses realistic User-Agents and SSL verification overrides to securely fetch the raw RSS/Atom feeds from governmental servers.
- **Optimistic State Management:** Changing a lead's status instantly moves it on the Kanban board without waiting for the network, providing a snappy experience. If the HTTP request fails, the UI rolls back automatically.
- **Drag-and-Drop Interaction:** Full native HTML5 support to move leads between columns fluidly via Drag-and-Drop, simplifying state management logic.
- **Idempotent Extractions:** The extractor checks the DB for existing URLs before saving, meaning the user can safely click "Extract Feed" multiple times without causing duplicated rows.
- **Enterprise Design:** Completely stripped of distracting colors, the UI follows a "Slate & Blue" corporate guideline, suitable for C-level presentation and daily high-volume usage.
