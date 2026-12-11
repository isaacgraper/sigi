<p align="center">
  <strong>English</strong> · <a href="README.pt-BR.md">Português</a>
</p>

<p align="center">
  <img src="docs/assets/banner.png" alt="SIGI: every insumo traced from ATA to delivery, in one auditable platform for your organization" width="100%">
</p>

<p align="center">
  <a href="https://github.com/isaacgraper/sigi/releases/latest"><img src="https://img.shields.io/github/v/release/isaacgraper/sigi?label=release&color=1e345e" alt="Latest release"></a>
  <a href="https://github.com/isaacgraper/sigi/actions/workflows/backend-ci.yml"><img src="https://github.com/isaacgraper/sigi/actions/workflows/backend-ci.yml/badge.svg" alt="Backend CI"></a>
  <a href="https://github.com/isaacgraper/sigi/actions/workflows/frontend-ci.yml"><img src="https://github.com/isaacgraper/sigi/actions/workflows/frontend-ci.yml/badge.svg" alt="Frontend CI"></a>
  <a href="https://isaacgraper.github.io/sigi/"><img src="https://img.shields.io/badge/API-OpenAPI-1e345e" alt="API docs"></a>
  <img src="https://img.shields.io/badge/stack-FastAPI%20%C2%B7%20Next.js%20%C2%B7%20PostgreSQL-1e345e" alt="Stack: FastAPI, Next.js, PostgreSQL">
</p>

# SIGI: Sistema Integrado de Governança de Insumos

SIGI is a supply-governance platform for **a single public organization**. It
follows every insumo through the administrative cycle, from the ATA de Registro
de Preços, through each Nota de Empenho, to the Notas Fiscais that prove
delivery, and keeps an audit trail that nobody can rewrite.

It replaces the spreadsheet and the e-mail threads that usually carry this work,
so the team can answer "where is this process?" and "do we still have saldo to
buy this?" in one place, and answer an audit question in minutes.

## See it in action

<p align="center">
  <a href="docs/process/test-walkthrough.mp4">
    <img src="docs/assets/walkthrough.gif" alt="A walkthrough of SIGI: login, the dashboard, ATAs and their saldo, Notas de empenho, registering a Nota fiscal, the Histórico and the reports" width="880">
  </a>
</p>

<p align="center">
  <sub>A 15-second tour of the main path, with captions in Portuguese.
  <a href="docs/process/test-walkthrough.mp4">Watch the MP4</a> ·
  <a href="docs/process/test-walkthrough.md">Follow the same path step by step</a></sub>
</p>

## Built for one organization

SIGI is single-tenant by design. One installation serves one organization: its
members, its catalogue of insumos, its ATAs and fornecedores, and one audit
trail. There is no tenant switching and no data shared between organizations.
To serve another organization, you run another installation.

That choice keeps the platform simple to run on the organization's own
infrastructure with Docker Compose, lets members sign in through the
organization's own identity provider, and keeps the audit trail a single,
complete record for prestação de contas.

## Features

**The supply cycle**

- **ATAs and fornecedores:** register an ATA, run its lifecycle, record
  corrections, aditivos and reajuste requests, and get alerts for renewals and
  reajustes before they come due.
- **Insumo catalogue:** three levels of grupos de materiais, substitution and
  discontinuation, unit prices kept to five decimals, and CSV import for the
  catalogue and for an ATA's items, checked before anything is written.
- **Notas de empenho:** five stages in a fixed order (demanda, validação de
  saldo, pré-empenho, envio ao fornecedor, NE emitida), with no stage skipped.
  Only a gestor can revert a stage, and only with a justification.
- **Saldo you can trust:** saldo is always calculated from the NEs, never typed
  in or stored. Each ATA shows what is available, reserved and empenhado, per
  insumo.
- **Notas fiscais:** every NF is bound to an NE, with conferência, devolução,
  quarentena and release, and each NE shows what it is still waiting for.

**Governance**

- **Immutable history:** every change is recorded in the same transaction as the
  change itself, and the database refuses to update or delete a history row.
- **Insumo traceability:** follow one insumo's whole cycle, and see the history
  of any ATA, NE or NF.
- **Reports and exports:** four reports in CSV or PDF, read as they stood on a
  reference date, and an export on every list, with its filters.
- **Notifications:** ATA notices under the header bell, and a daily or weekly
  e-mail summary that each member chooses.

**Access and security**

- **Three perfis:** `gestor` runs the cycle and the team, `servidor` works it day
  to day, and `auditor` reads everything and changes nothing.
- **Sign-in:** local accounts with refresh-token rotation and lockout, or the
  organization's identity provider over OIDC. Members join by invitation.
- **Enforced on the server:** every endpoint checks permissions, the application
  connects with a restricted database role, and requests are rate limited.

## How it works

```mermaid
flowchart LR
    ATA["ATA de Registro de Preços"] --> NE["Nota de Empenho<br/>5 stages"]
    NE --> NF["Nota Fiscal<br/>conferência"]
    NF --> C["Conclusão"]
    NE -. "reserves and commits" .-> S[("Saldo<br/>derived from the NEs")]
    ATA -. "contracted value" .-> S
```

An NF always belongs to an NE, and reaches its ATA through that NE. An NE
reserves saldo at pré-empenho and commits it when the NE is issued. Data from
the organization's other systems, such as DOMS and e-Publica, comes in by CSV
import: SIGI makes no live calls to them.

```text
browser → Caddy (production) → Next.js → FastAPI → PostgreSQL 16
```

## Tech stack

| Layer | Technology |
| --- | --- |
| Backend | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic |
| Database | PostgreSQL 16, with separate owner and application roles |
| Frontend | Next.js (App Router), React, TypeScript, Tailwind CSS |
| Auth | JWT RS256 access token with an httpOnly refresh token, OIDC |
| Runtime | Docker Compose, on the organization's own server |
| Quality | pytest on a real PostgreSQL, Vitest, Playwright on Chromium, Firefox and WebKit, pre-commit, gitleaks, SonarQube |

## Getting started

You need [Docker](https://docs.docker.com) with Docker Compose.

```bash
git clone https://github.com/isaacgraper/sigi.git
cd sigi
cp .env.example .env
docker compose up --build
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.cli seed-dev-admin
```

Open <http://localhost:3000> and sign in as `admin@sc.gov.br` / `admin`. This
gestor exists only in development (`APP_ENV=development`).

To fill the screens with sample data (grupos, insumos, fornecedores, ATAs in
several states, items, aditivos and reajustes), load the demo set. It also
creates `servidor@sc.gov.br` / `servidor` and `auditor@sc.gov.br` / `auditor`,
runs only once, and only in development:

```bash
docker compose exec backend python -m app.cli seed-demo
```

After you update the code, run `alembic upgrade head` again: the container does
not apply migrations on its own.

### Running in production

In production, the first gestor is created from the command line with
`python -m app.cli bootstrap-gestor`, and every other member is invited from the
Membros screen. [`docs/process/deploy-vps.md`](docs/process/deploy-vps.md)
covers a server deployment behind Caddy and the automatic deploy, and
[`docs/GETTING-STARTED.md`](docs/GETTING-STARTED.md) covers the first gestor,
the support contact and the proxy settings.

### Developing

You need Python 3.12, [Poetry](https://python-poetry.org) 2.x, Node.js 22 and
PostgreSQL 16 (the one in Docker Compose works).

```bash
# Backend
cd backend
poetry sync --all-groups
poetry run pre-commit install --install-hooks \
    --hook-type pre-commit --hook-type commit-msg --hook-type pre-push

# Frontend
cd frontend
npm ci
npm run dev        # http://localhost:3000, with the API on http://localhost:8000
```

| Task | Command |
| --- | --- |
| Backend tests | `poetry run pytest` |
| Coverage (70% minimum) | `poetry run pytest --cov=app --cov-fail-under=70` |
| Lint and format | `poetry run ruff check .` · `poetry run ruff format .` |
| Every check at once | `poetry run pre-commit run --all-files` |
| Frontend unit tests | `npm run test` |
| End-to-end tests | `npm run test:e2e` (with the API and the frontend running) |

Backend tests use a real PostgreSQL: set `TEST_DATABASE_URL_ADMIN`, or leave it
unset and `testcontainers` starts one with Docker. Environment variables, tests
and deployment are described in [`SETUP.md`](SETUP.md), in Portuguese.

## Documentation

| Where | What you find |
| --- | --- |
| [`docs/`](docs/README.md) | The documentation map and the reading order for a new contributor |
| [`docs/product/glossary.md`](docs/product/glossary.md) | The domain vocabulary. Start here |
| [`docs/specs/`](docs/specs) | Specifications with acceptance criteria. Nothing is built without an approved spec |
| [`docs/architecture/adr/`](docs/architecture/adr) | Architecture decisions and their reasons |
| [`DESIGN.md`](DESIGN.md) | Visual identity and screen patterns |
| [API docs](https://isaacgraper.github.io/sigi/) | The backend's OpenAPI in Swagger UI |
| [`CHANGELOG.md`](CHANGELOG.md) | What changed in each release |
| [`docs/presentations/`](docs/presentations) | The Demo Day deck, as PDF and PowerPoint |

## Contributing

Every change reaches production through a reviewed Pull Request. `main` only
takes releases, and all work is integrated in `dev`:

1. Start from an up-to-date `dev`: `git checkout dev && git pull origin dev`
2. Create a branch named after the work: `git checkout -b add/my-feature-spec-0001`
3. Make atomic commits: `git commit -m "feat: my feature [SPEC-0001]"`
4. Push the branch: `git push -u origin HEAD`
5. Open a Pull Request **into `dev`**

Read the [contributing guide](CONTRIBUTING.md) before your first PR. The branch
model and the release process are in
[`docs/process/branching-and-releases.md`](docs/process/branching-and-releases.md).
Domain words such as ATA, NE, NF, saldo and insumo stay in Portuguese in code,
in the database and on screen.

---

<p align="center">
  Built by <strong>Isaac Kleimmann Graper</strong> · 2026
</p>
