# DEPENDENCIES

Material de estudo para a prova de autoria: o que cada dependência faz e por que está aqui.
Fontes: `backend/pyproject.toml`, `frontend/package.json`, `docker-compose*.yml`.
Regra do projeto: nenhuma dependência nova sem justificativa na seção de plano da spec.

## 1. Visão geral

| Camada | Tecnologia |
| --- | --- |
| Backend | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic |
| Banco | PostgreSQL 16 |
| Frontend | Next.js (App Router), React 19, TypeScript, Tailwind 4 |
| Autenticação | JWT RS256 (15 min) + refresh opaco (7 dias), OIDC (Entra ID) |
| Execução | Docker + Docker Compose, Caddy na frente em produção |
| CI/CD | GitHub Actions, deploy por SSH na VPS |
| Testes | pytest + testcontainers (backend), Vitest + Playwright (frontend) |

## 2. Backend (`backend/pyproject.toml`)

### Em produção

| Pacote | Para que serve | Onde aparece |
| --- | --- | --- |
| `fastapi` | Framework web: rotas, injeção de dependência (`Depends`), OpenAPI/Swagger | `app/api/`, `app/main.py` |
| `uvicorn[standard]` | Servidor ASGI que roda o FastAPI | `CMD` do `backend/Dockerfile` |
| `pydantic[email]` | Validação de entrada e saída. O extra `email` fornece o `EmailStr` | `app/schemas/` |
| `pydantic-settings` | Lê variáveis de ambiente para a classe `Settings` | `app/core/config.py` |
| `sqlalchemy` | ORM e consultas | `app/models/`, `app/repositories/` |
| `alembic` | Migrations | `backend/migrations/` |
| `psycopg[binary]` | Driver do PostgreSQL | `DATABASE_URL` (`postgresql+psycopg://`) |
| `bcrypt` | Hash de senha, custo 12 | `app/core/passwords.py` |
| `pyjwt[crypto]` | Assina e verifica o JWT RS256, e valida o token do provedor OIDC | `app/core/security.py`, `app/services/oidc.py` |
| `httpx2` | Cliente HTTP, só para o OIDC (troca de código e JWKS). Não há cliente para DOMS ou e-Publica | `app/services/oidc.py` |
| `fpdf2` | Gera os relatórios em PDF | `app/services/relatorio_files.py` |

### Só desenvolvimento

| Pacote | Para que serve |
| --- | --- |
| `pytest`, `pytest-cov` | Testes e cobertura |
| `testcontainers[postgres]` | Sobe um PostgreSQL real nos testes (nunca SQLite) |
| `ruff` | Lint e formatação |
| `mypy` | Checagem de tipos |
| `pre-commit` | Roda ruff, mypy, convenção de commit e proibição de dado pessoal antes do commit |

Gerenciador: **Poetry** (`poetry.lock` trava as versões, `package-mode = false` porque é uma aplicação).

## 3. Frontend (`frontend/package.json`)

### Em produção

| Pacote | Para que serve |
| --- | --- |
| `next` | Framework: rotas por pasta, Server Components, proxy (`proxy.ts`) |
| `react`, `react-dom` | Interface |
| `tailwindcss`, `@tailwindcss/postcss` | Estilo |
| `@radix-ui/*` (dialog, alert-dialog, dropdown-menu, select, label, slot) | Componentes acessíveis sem estilo (modais, menus, selects) |
| `class-variance-authority`, `clsx`, `tailwind-merge` | Montar classes de estilo e variantes |
| `lucide-react` | Ícones |
| `sonner` | Notificações em toast |

### Só desenvolvimento

| Pacote | Para que serve |
| --- | --- |
| `typescript` | Tipos |
| `vitest`, `jsdom`, `@testing-library/*` | Testes unitários |
| `@playwright/test`, `@axe-core/playwright` | Testes ponta a ponta (Chromium, Firefox, WebKit) e acessibilidade |
| `eslint`, `eslint-config-next` | Lint |
| `@vitejs/plugin-react`, `vite` | Suporte do Vitest |

Gerenciador: **npm** (`package-lock.json`).

## 4. Infraestrutura

| Item | Para que serve |
| --- | --- |
| `postgres:16` | Banco. O script `infra/postgres/init/01-roles.sh` cria o papel restrito `sigi_app` |
| `caddy:2` | Único serviço exposto à internet (80/443), faz proxy para o frontend. Com domínio, emite HTTPS sozinho |
| Docker Compose | `docker-compose.yml` (dev) e `docker-compose.prod.yml` (VPS) |
| GitHub Actions | `backend-ci`, `frontend-ci`, `api-docs`, `deploy` |
| `appleboy/ssh-action` | Passo do `deploy.yml` que entra na VPS por SSH, travado por commit e fingerprint |
| `gitleaks` | Varredura de segredos no CI |

## 5. Perguntas que podem cair

- **Por que FastAPI?** Tipos e validação com Pydantic, injeção de dependência (`Depends`) que carrega a decisão de permissão em cada rota, e OpenAPI de graça.
- **Por que SQLAlchemy e Alembic?** ORM maduro para Postgres e migrations versionadas. O `alembic check` prova que model e banco batem.
- **Por que `bcrypt` e não outra coisa?** A spec (AC-0001-05) fixa o algoritmo e o custo. A senha passa por SHA-256 antes, porque o bcrypt trunca em 72 bytes.
- **Por que `pyjwt[crypto]`?** Assinar JWT RS256 e verificar o token do provedor. O extra `crypto` traz a biblioteca `cryptography`.
- **Por que `httpx2` se não há integração externa?** Só para o OIDC (identidade). DOMS e e-Publica não têm cliente (ADR-0002).
- **Por que Next.js?** Server Components, rotas por pasta e um proxy same-origin para a API, o que permite cookie httpOnly do refresh token.
- **Por que testcontainers?** Triggers, `REVOKE` e `NUMERIC` não existem no SQLite. O teste só prova algo contra o Postgres real.
- **Por que Caddy?** Reverse proxy simples, com HTTPS automático quando houver domínio.
