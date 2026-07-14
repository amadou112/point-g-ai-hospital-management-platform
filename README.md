# Point G AI Hospital Management Platform (PG-HMP)

**AI-Powered Hospital Operations, Patient Care & Healthcare Intelligence Platform**

> **DEMONSTRATION SYSTEM — SYNTHETIC DATA ONLY.** This is a portfolio project
> for a fictional hospital in Mali. It contains no real patient data and is
> not a certified medical device. See [CLAUDE.md](CLAUDE.md) for the full
> product spec, guardrails, and phased roadmap this build follows.

This repository implements **Phase 1: Foundation**, the full **Phase 2**
patient/admissions/bed-management slice, and a **breadth-first pass across
every remaining CLAUDE.md §15 module** (Clinical through Administration) —
each backed by real database models and seeded synthetic data, not static
placeholders. See [Known limitations](#known-limitations) for what's
intentionally left shallow (mostly: read-only browsing rather than full
transactional workflows) in this pass.

---

## Architecture

```
frontend/   Next.js 16 (App Router) + TypeScript + Tailwind v4 + shadcn/ui
backend/    FastAPI + SQLAlchemy 2 + Alembic, managed with uv
            Postgres 16 (data) · Redis 7 (reserved for caching/queues)
scripts/    seed_database.py — synthetic Phase 1 dataset generator
tests/      tests/backend (pytest, top-level) · frontend tests live in
            frontend/tests (see note below)
docker-compose.yml   postgres, redis, backend, frontend
```

Auth: JWT access + refresh tokens in httpOnly cookies, issued by
`POST /api/v1/auth/login`. RBAC is modeled as `User → Role → Permission`
(many-to-many), enforced via a `require_permissions(...)` FastAPI
dependency ([backend/app/api/deps.py](backend/app/api/deps.py)). Every
login is written to `audit_logs`.

**Why frontend tests live in `frontend/tests`, not `tests/frontend`:**
pnpm does not hoist `node_modules` above the workspace it belongs to, so
Vite/Vitest can't resolve package imports from files outside `frontend/`.
Backend tests don't have this problem (Python resolves `app` via
`pythonpath` in `backend/pyproject.toml`), so `tests/backend` works as a
normal top-level directory.

---

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (for Postgres/Redis, and optionally the full stack)
- [Node.js](https://nodejs.org/) 22+ and [pnpm](https://pnpm.io/) (`npm install -g pnpm`)
- Python 3.12 and [uv](https://docs.astral.sh/uv/) (`irm https://astral.sh/uv/install.ps1 | iex` on Windows, or see uv docs)

## Ports

Default ports were remapped to avoid clashing with other local projects
on this machine. Adjust in `.env` if you hit a conflict of your own:

| Service    | Host port | Notes                              |
|------------|-----------|-------------------------------------|
| Postgres   | 5435      | `POSTGRES_PORT`                     |
| Redis      | 6379      | standard                            |
| Backend    | 8025      | `BACKEND_PORT`                      |
| Frontend   | 3020      | hardcoded in `frontend/package.json` scripts |

If a port is unexpectedly already bound on Windows even after stopping
the process using it, it's usually a stale Docker Desktop / Hyper-V port
reservation, not a real conflict — pick a different port rather than
debugging it.

---

## Setup

1. **Copy environment files:**

   ```bash
   cp .env.example .env
   cp .env.example backend/.env
   cp frontend/.env.local.example frontend/.env.local
   ```

2. **Start Postgres and Redis:**

   ```bash
   docker compose up -d postgres redis
   ```

3. **Install backend dependencies and run migrations:**

   ```bash
   cd backend
   uv sync
   uv run alembic upgrade head
   ```

4. **Seed synthetic demo data** (roles, departments, beds, ~200 patients,
   and one demo login per hospital role from CLAUDE.md §3):

   ```bash
   uv run python ../scripts/seed_database.py
   ```

   All seeded users share the password `Demo1234!`, with emails of the
   form `<role>@pointg-hospital.ml` (e.g.
   `system.administrator@pointg-hospital.ml`,
   `physician@pointg-hospital.ml`). Pass `--reset` to wipe and reseed.

5. **Install frontend dependencies:**

   ```bash
   cd ../frontend
   pnpm install
   ```

## Running locally (dev servers, no Docker for the apps)

```bash
# Terminal 1 — backend (from backend/)
uv run uvicorn app.main:app --host 0.0.0.0 --port 8025 --reload

# Terminal 2 — frontend (from frontend/)
pnpm dev
```

Visit `http://localhost:3020/login`.

> **Windows note:** don't run `uv run fastapi dev` in a plain Windows
> terminal — its Rich-powered banner prints an emoji that crashes on the
> default cp1252 console encoding. Use `uvicorn` directly as shown above
> (works fine either way inside Docker, which defaults to UTF-8).

### Skipping login during development

Set `DISABLE_AUTH=true` in `backend/.env` **and**
`NEXT_PUBLIC_DISABLE_AUTH=true` in `frontend/.env.local` (both flags must
match) to skip the login screen entirely. The frontend proxy stops
redirecting to `/login`, and the backend's `get_current_user` falls back
to the seeded `system_administrator` user instead of requiring a session
cookie — so every page and API call works with full permissions, no
login required. The login page, backend auth endpoints, and RBAC are all
untouched; this only skips *enforcing* them. Both flags default to
`false` in the `.env.example` files. Restart both dev servers after
flipping either flag — Next.js inlines `NEXT_PUBLIC_*` vars at server
start, and `uv run uvicorn --reload` doesn't watch `.env` for changes.

## Running fully in Docker

```bash
docker compose up -d --build
```

This builds and runs all four services. The backend and frontend containers
bind-mount your working tree for live reload, with `.venv` / `node_modules`
kept in anonymous volumes so the container's Linux dependencies aren't
shadowed by your host's (Windows) ones. **First boot reinstalls
`node_modules` inside that fresh volume** (~2–3 minutes) even though the
image already has them baked in — a known quirk of Docker Desktop's volume
population on this setup. Subsequent restarts are fast.

---

## Tests

```bash
# Backend — 64 tests: auth (+ dev auth-bypass), RBAC, patients, beds/admissions,
# the 15 new breadth modules' list endpoints, executive summary, security/JWT, health
cd backend
uv run pytest

# Backend lint/type-check
uv run ruff check .
uv run mypy app

# Frontend — component + lib tests (Vitest)
cd frontend
pnpm test

# Frontend type-check
pnpm exec tsc --noEmit
```

---

## What's implemented

**Breadth-first module pass — Clinical through Administration**

Every one of the 20 remaining CLAUDE.md §15 sections (Clinical,
Appointments, Emergency, Pharmacy, Laboratory, Radiology, Surgery, Staff,
Inventory, Procurement, Equipment, Facilities, Ambulances, Finance, Public
Health, Documents, AI Copilot, Digital Twin, Reports, Administration) now
has a real, functional page backed by an actual database table (15 new
SQLAlchemy models — `Encounter`, `Appointment`, `EmergencyCase`,
`Medication`, `LabOrder`, `ImagingOrder`, `Surgery`, `InventoryItem`,
`PurchaseOrder`, `Equipment`, `MaintenanceRequest`, `Ambulance`, `Invoice`,
`DiseaseCase`, `Document`) and seeded synthetic data, rather than a
"coming soon" placeholder:

- **List/detail views** with search, status filters, and pagination for
  every module, sharing a common `ListPageShell` layout and
  `usePaginatedResource` hook.
- **Reports**: bed-occupancy-by-department and admissions-vs-discharges
  charts (Recharts, using the validated chart-color tokens), plus a
  financial summary — all backed by new aggregate endpoints on
  `/api/v1/reports/*`.
- **AI Copilot**: real computed insights (busiest department, low-stock
  medications, stale lab orders, open maintenance tickets, overdue
  invoices) from `/api/v1/ai/insights` — rule-based analysis of live
  data, explicitly *not* an LLM, with a disclaimer saying so.
- **Digital Twin**: a schematic department-occupancy visualization
  (animated capacity bars, not a 3D scene or IoT feed) driven by the same
  real bed data as the Beds board.
- **Administration**: a tabbed Users / Roles / Audit Log view reading the
  existing RBAC and audit-log tables, gated behind `admin:manage`.
- **Staff**: lists the existing `Employee` records (no new model needed).
- This pass is deliberately **read-only** — list and detail endpoints
  only, no create/update/delete workflows for these 15 new domains (unlike
  Patients and Beds/Admissions, which have full CRUD). Adding a
  transactional workflow to any one of them (e.g. a real appointment
  booking flow, or lab-result entry) is the natural next increment.
- Fully translated across all four locales (en/fr/es/ar), including RTL
  Arabic, verified end-to-end in a real browser.

**Phase 2 — Admissions & bed management**

- `Admission` model + service layer enforcing one active admission per
  patient; admit/transfer/discharge workflows with a live bed board
  (`/beds`), RBAC-gated (`beds:manage`) and audit-logged.
- Admission status surfaced on the patient profile page.

**Phase 1 — Foundation**

- Monorepo layout matching CLAUDE.md §11
- Docker Compose: Postgres, Redis, backend, frontend
- Core models: `User`, `Role`, `Permission` (+ `role_permissions`),
  `Employee`, `Department`, `Patient`, `Room`, `Bed`, `AuditLog`
- Alembic migration for the above
- JWT auth (access + refresh cookies), bcrypt password hashing,
  `require_permissions(...)` RBAC dependency, login audit logging
- Synthetic seed script: 18 RBAC roles matching CLAUDE.md §3, 24
  permissions, 12 departments, ~36 rooms / ~110 beds, one demo employee
  + login per role, 200 synthetic Malian patients
- Executive dashboard shell: real counts (patients, beds, occupancy,
  departments, staff) served from `/api/v1/reports/executive-summary`
- Shared layout: sidebar nav (all 23 CLAUDE.md §15 sections), topbar,
  persistent "synthetic data" banner, route protection via `proxy.ts`
- Placeholder pages for every not-yet-built module, each labeled with
  its planned phase (per CLAUDE.md build instruction #8 — no
  undocumented dead buttons)
- Health-check endpoints (`/api/v1/health`, `/api/v1/health/db`)

**Phase 2 (partial) — Patient registration & search**

- `GET/POST /api/v1/patients`, `GET/PATCH /api/v1/patients/{id}`:
  pagination, search (name/patient number/phone), filter by DOB/gender,
  RBAC-gated (`patients:view` / `patients:manage`), audit-logged
- Duplicate-patient detection on create (name + DOB match) — returns
  409 with candidate records unless `?force=true`
- Frontend: patients list (search + pagination), registration form
  (React Hook Form + Zod, with a duplicate-confirmation dialog), and a
  read-only patient profile page

**Design system pass**

- Palette: warm terracotta/coral primary + deep teal + gold, in place of
  the generic clinical-blue default — grounded in Sahel/Mali visual
  references (baobab trees, savanna) rather than generic hospital-teal.
  Every color pairing is WCAG-contrast validated (light and dark mode)
  using the `dataviz` skill's `validate_palette.js`; the 5-color chart
  set is validated for CVD-safe categorical separation.
  Dark mode is fully wired up (`next-themes`, toggle in the topbar) —
  it was previously unreachable dead CSS.
- Motion: Framer Motion page transitions, staggered dashboard-card
  entrances, a subtle mouse-tracked tilt on stat cards, and hover
  micro-interactions throughout (`frontend/components/motion/`).
  Deliberately *not* a Three.js/WebGL scene — current guidance favors
  lightweight 2D-depth motion for data-dense ops dashboards over heavier
  3D, which risks feeling gimmicky here.
- Images: of the 23 `images/P1.jpg`–`P23.jpg` stock assets provided, 5
  were curated into `frontend/public/brand/` — `Logo.jpg` →
  `hospital-illustration.jpg`, `P4` → `clinician-portrait.png`, `P7` →
  `baobab-community.png`, `P19` → `care-team.png`, `P20` →
  `africa-map.png`. The rest were inconsistent in quality/style
  (generic 3D clipart, graphic macro photography) or, in one case, real
  photojournalism of identifiable patients in a vulnerable setting that
  isn't appropriate to reuse decoratively.
  **Only `baobab-community.png` is wired in so far** (the login page
  hero — see `app/(auth)/login/page.tsx`); the other four are curated
  and ready for the Staff/Clinical/Administration modules in upcoming
  phases rather than forced in before there's a real place for them.

**Internationalization — English, French, Spanish, Arabic (RTL)**

- `next-intl` with cookie-based locale switching (no `/en/`, `/fr/` URL
  prefixes — appropriate for an authenticated internal app, not a
  public marketing site). A language switcher lives in the topbar and
  on the login page; picking a language sets a `pghmp_locale` cookie
  and re-renders server-side.
- All existing UI strings are translated across all four locales:
  navigation, login, dashboard, and the patients module (list, search,
  registration form, profile). Translation files: `frontend/messages/*.json`.
- Arabic renders fully right-to-left (`dir="rtl"` on `<html>`, driven by
  locale) — the whole layout mirrors automatically via standard
  flexbox/logical CSS properties, no bespoke RTL styles were needed
  beyond isolating inherently-LTR content (phone numbers, patient
  numbers) with `dir="ltr"` so they don't get visually reordered by the
  surrounding RTL context.
- Arabic pluralization is simplified to ICU's `one`/`other` categories
  rather than the full CLDR set (`zero`/`one`/`two`/`few`/`many`/`other`) —
  functionally safe (ICU falls back to `other`) but not grammatically
  exact for every count. Worth revisiting if Arabic becomes a primary
  locale rather than a secondary one.
- **Bug found and fixed along the way:** this shadcn/base-ui setup's
  `Menu.Item` has no `onSelect` prop — only `onClick`. The topbar's
  "Sign out" button was built with `onSelect` from day one and had
  *never actually fired* via mouse click; it was only ever exercised
  through the backend API test, not a real browser click. Every
  `DropdownMenuItem` in the app (sign-out, language switcher) now uses
  `onClick`. Also fixed: `DropdownMenuLabel` needs a `DropdownMenuGroup`
  wrapper in this base-ui version (was throwing on open), and
  `Select.Value` shows the raw stored value by default rather than the
  matched item's label — the gender/payment-category selects now pass
  an explicit label-mapping render function.

## Known limitations

- **The 15 new domain modules (Clinical through Documents, plus AI
  Copilot/Digital Twin/Reports/Administration) are read-only** — list and
  detail views only. There's no "admit a lab order", "book an
  appointment", "dispense a medication", or "receive a purchase order"
  workflow yet; only Patients and Beds/Admissions have full CRUD with
  RBAC-gated mutations and audit logging. Each module's router
  (`backend/app/api/v1/<module>.py`) is a natural, self-contained place to
  add a mutation when one becomes the priority.
- **AI Copilot is rule-based, not an LLM** — `/api/v1/ai/insights`
  computes a handful of real thresholds (occupancy, low stock, stale lab
  orders, overdue invoices) directly from the database. No RAG/LangGraph
  layer exists yet; that's still Phase 5.
- **Patient records can't be edited from the UI yet** — the `PATCH`
  endpoint exists and is tested, but there's no edit form.
- **No AI/RAG layer yet** (LangGraph agents, ChromaDB/pgvector,
  embeddings) — that's Phase 5.
- **SQLAlchemy is synchronous**, not async — fine for the current load;
  worth revisiting if/when the API needs to scale.
- **Redis is provisioned but unused** — no caching or Celery/background
  jobs wired up yet.
- Only Postgres/Redis were validated as long-running containers across
  many iterations; the backend/frontend containers were smoke-tested
  once end-to-end (see Setup section) but haven't been used as the
  primary daily-dev workflow — local `uv run` / `pnpm dev` is faster to
  iterate with.

## Recommended next task

Pick one of the 15 read-only breadth modules and give it real depth: a
booking flow for Appointments, result entry for Laboratory/Radiology, a
dispensing flow for Pharmacy, or a receiving flow for Procurement are all
natural candidates, following the same pattern already established by
Beds/Admissions (service-layer validation + RBAC-gated mutation endpoint +
audit logging + a real dialog/form in the frontend).
