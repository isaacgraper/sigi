# SETUP

Material de estudo para a prova de autoria. Tudo aqui foi conferido no repositório.

## 1. Rodar local (Docker)

```bash
git clone https://github.com/isaacgraper/sigi.git
cd sigi
cp .env.example .env
docker compose up --build
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.cli seed-dev-admin
```

- Abrir `http://localhost:3000`, login `admin@sc.gov.br` / `admin`.
- Dados fictícios (insumos, ATAs, etc.): `docker compose exec backend python -m app.cli seed-demo`.
  Também cria `servidor@sc.gov.br` / `servidor` e `auditor@sc.gov.br` / `auditor`.
- Seeds só funcionam com `APP_ENV=development`.
- O container **não** aplica migration sozinho. Depois de atualizar o código, rode `alembic upgrade head` de novo.

### O que o `docker-compose.yml` sobe

| Serviço | O que é | Porta |
| --- | --- | --- |
| `db` | PostgreSQL 16, roda `infra/postgres/init/01-roles.sh` (cria o papel restrito `sigi_app`) | 5432 |
| `backend` | FastAPI | 8000 |
| `frontend` | Next.js, repassa `/api/v1` ao backend (`API_ORIGIN`) | 3000 |

## 2. Rodar local (sem Docker, para desenvolver)

Pré-requisitos: Python 3.12, Poetry 2.x, Node 22, PostgreSQL 16.

```bash
# backend
cd backend
poetry sync --all-groups
poetry run alembic upgrade head
poetry run uvicorn app.main:app --reload                    # http://localhost:8000

# frontend (outro terminal)
cd frontend
npm ci
npm run dev                                                  # http://localhost:3000
```

## 3. Variáveis de ambiente

Lidas em `backend/app/core/config.py` (`pydantic-settings`). Os defaults são de desenvolvimento.

| Variável | Para quê |
| --- | --- |
| `DATABASE_URL` | Conexão da aplicação, papel **restrito** `sigi_app` |
| `DATABASE_URL_ADMIN` | Só o Alembic usa, papel **dono** das tabelas |
| `APP_ENV` | `development` (seeds, chaves JWT efêmeras) ou `staging` |
| `JWT_PRIVATE_KEY` / `JWT_PUBLIC_KEY` | Par RS256 que assina o access token. Obrigatório fora de `development` |
| `HMAC_PEPPER` | Chave do HMAC (lockout, refresh token, e-mail na auditoria). Trocar quebra a continuidade do lockout |
| `CORS_ORIGINS` | Origens permitidas |
| `OIDC_ENABLED`, `OIDC_ISSUER`, `OIDC_CLIENT_ID`, `OIDC_CLIENT_SECRET`, `OIDC_REDIRECT_URI` | Login institucional (Entra ID) |
| `API_ORIGIN` | Frontend: para onde o proxy do Next.js repassa `/api/v1` |

Valores de regra também estão em `config.py`: `access_token_ttl_minutes` (15), `refresh_token_ttl_days` (7),
`bcrypt_cost` (12), `password_min_length` (12), `max_login_attempts` (5), `lockout_minutes` (15).

**Dois papéis de banco:** a app usa `sigi_app` (sem UPDATE/DELETE em `historico_movimentacao`). As migrations usam o dono.
Com um papel só, a imutabilidade da auditoria seria falsa.

## 4. Testes

```bash
cd backend
poetry run pytest                                   # tudo (sobe um Postgres via testcontainers, precisa de Docker)
poetry run pytest tests/test_saldo.py               # um arquivo
poetry run pytest -k AC_0006_09                     # um critério de aceite
poetry run pytest --cov=app --cov-report=term-missing --cov-report=html   # cobertura (relatório em htmlcov/)
poetry run ruff check . && poetry run ruff format --check .
poetry run mypy app migrations tests
```

- Sem Docker: `export TEST_DATABASE_URL_ADMIN=postgresql+psycopg://...` apontando para um Postgres seu.
- Os testes usam PostgreSQL real, nunca SQLite (triggers, `REVOKE` e `NUMERIC` não existem lá).

```bash
cd frontend
npm run test            # Vitest (tests/)
npm run test:e2e        # Playwright (e2e/), com API e frontend rodando
npm run lint
npm run build
```

Cobertura que o professor pede: **75% backend, 25% frontend**. O gate do projeto hoje é 70% no backend,
e o Vitest sozinho mede cerca de 13% no frontend.

## 5. Estrutura

```
backend/app/
  main.py            create_app(): middlewares, handlers, routers, verify_coverage
  api/               rotas FastAPI (HTTP e permissão)
  services/          regras de negócio (RN)
  repositories/      consultas SQLAlchemy
  models/            tabelas (ORM)
  schemas/           entrada/saída (Pydantic)
  constants/         valores fixos e labels
  core/              config, db, segurança, CNPJ, relógio
backend/migrations/  Alembic
backend/tests/       pytest
frontend/app/        telas (a pasta é a rota, page.tsx é a tela)
frontend/components/ componentes por módulo
frontend/lib/        tipos, formatação, hooks de leitura/escrita
docs/                specs, ADRs, requisitos
infra/               papéis do Postgres e Caddyfile
```

Caminho de uma requisição: browser → (Caddy em produção) → Next.js → `/api/v1` → `api/` → `services/` → `repositories/` → PostgreSQL.

## 6. CI/CD e deploy

- **CI:** `.github/workflows/backend-ci.yml` e `frontend-ci.yml`. Detectam o que mudou e rodam só isso. Etapas do backend: `poetry check`, ruff, formatação, constantes, mypy, testes do diff, testes com cobertura, gitleaks.
- **Deploy:** `.github/workflows/deploy.yml`, disparado por push na `main`.
  1. Confere os secrets (`VPS_HOST`, `VPS_USER`, `VPS_SSH_KEY`, `VPS_FINGERPRINT`, `VPS_PROJECT_PATH`).
  2. SSH na VPS (`appleboy/ssh-action`, com fingerprint do host).
  3. `git fetch`, `git reset --hard origin/main`.
  4. `docker compose -f docker-compose.prod.yml --env-file .env.prod up -d --build`.
  5. `alembic upgrade head` dentro do container.
  6. Espera `/health` por até 60 s. Se falhar, o job fica vermelho com os logs.
  7. `docker image prune -f`.
- **Produção** (`docker-compose.prod.yml`): `db`, `backend`, `frontend` e `caddy`. Só o Caddy expõe portas (80/443).
- **Segredos:** `.env.prod` fica só na VPS, fora do git. Gerado por `scripts/gen-prod-env.sh <ip>`.
- **Rollback:** `git checkout v1.0.0` na VPS e `docker compose ... up -d --build`. Migration não é revertida.
- **Para deploy manual em vez de automático:** em `deploy.yml`, trocar `on: push: branches: [main]` por `on: workflow_dispatch`.
- **Monitoramento** (`docker-compose.monitoring.yml`, fora do deploy automático): Prometheus em `127.0.0.1:9090`, Grafana em `127.0.0.1:3001` e node-exporter, com o painel "SIGI infra" (uptime, CPU, memória, disco e carga da VPS). Acesso por túnel SSH.
- **SonarQube local** (`docker-compose.sonarqube.yml`, `sonar-project.properties`): analisa backend e frontend com os relatórios de cobertura. Passos em `docs/process/sonarqube.md`.

## 7. Comandos úteis

| Para quê | Comando |
| --- | --- |
| Ver logs do backend | `docker compose logs -f backend` |
| Criar o primeiro gestor (produção) | `docker compose exec backend python -m app.cli bootstrap-gestor --email <email>` |
| Enviar avisos e resumos por e-mail | `docker compose exec backend python -m app.cli notificar` |
| Ver a documentação da API | `http://localhost:8000/docs` |
