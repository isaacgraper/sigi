<p align="center">
  <a href="README.md">English</a> · <strong>Português</strong>
</p>

<p align="center">
  <img src="docs/assets/banner.pt-BR.png" alt="SIGI: cada insumo rastreado da ATA à entrega, em uma plataforma auditável para a sua organização" width="100%">
</p>

<p align="center">
  <a href="https://github.com/isaacgraper/sigi/releases/latest"><img src="https://img.shields.io/github/v/release/isaacgraper/sigi?label=vers%C3%A3o&color=1e345e" alt="Versão mais recente"></a>
  <a href="https://github.com/isaacgraper/sigi/actions/workflows/backend-ci.yml"><img src="https://github.com/isaacgraper/sigi/actions/workflows/backend-ci.yml/badge.svg" alt="CI do backend"></a>
  <a href="https://github.com/isaacgraper/sigi/actions/workflows/frontend-ci.yml"><img src="https://github.com/isaacgraper/sigi/actions/workflows/frontend-ci.yml/badge.svg" alt="CI do frontend"></a>
  <a href="https://isaacgraper.github.io/sigi/"><img src="https://img.shields.io/badge/API-OpenAPI-1e345e" alt="Documentação da API"></a>
  <img src="https://img.shields.io/badge/stack-FastAPI%20%C2%B7%20Next.js%20%C2%B7%20PostgreSQL-1e345e" alt="Stack: FastAPI, Next.js, PostgreSQL">
</p>

# SIGI: Sistema Integrado de Governança de Insumos

O SIGI é uma plataforma de governança de insumos para **uma única organização
pública**. Ele acompanha cada insumo pelo ciclo administrativo, da ATA de
Registro de Preços, passando por cada Nota de Empenho, até as Notas Fiscais que
comprovam a entrega, e mantém um histórico de auditoria que ninguém consegue
reescrever.

Ele substitui a planilha e os e-mails que costumam carregar esse trabalho. Assim
a equipe responde "em que pé está este processo?" e "ainda temos saldo para
comprar isto?" em um só lugar, e responde a uma pergunta de auditoria em
minutos.

## Veja funcionando

<p align="center">
  <a href="docs/process/test-walkthrough.mp4">
    <img src="docs/assets/walkthrough.gif" alt="Demonstração do SIGI: login, painel, ATAs e seu saldo, notas de empenho, registro de nota fiscal, histórico e relatórios" width="880">
  </a>
</p>

<p align="center">
  <sub>Um tour de 15 segundos pelo caminho principal.
  <a href="docs/process/test-walkthrough.mp4">Assistir ao MP4</a> ·
  <a href="docs/process/test-walkthrough.md">Seguir o mesmo caminho passo a passo</a></sub>
</p>

## Feito para uma organização

O SIGI atende uma única organização por instalação. Cada instalação tem os seus
membros, o seu catálogo de insumos, as suas ATAs e fornecedores e um único
histórico de auditoria. Não há troca entre organizações nem dados
compartilhados entre elas. Para atender outra organização, sobe-se outra
instalação.

Essa escolha deixa a plataforma simples de rodar na infraestrutura da própria
organização com Docker Compose, permite que os membros entrem pelo provedor de
identidade da organização e mantém o histórico de auditoria como um registro
único e completo para a prestação de contas.

## Funcionalidades

**O ciclo de insumos**

- **ATAs e fornecedores:** cadastre uma ATA, conduza o seu ciclo de vida,
  registre correções, aditivos e pedidos de reajuste, e receba alertas de
  renovação e de reajuste antes do prazo.
- **Catálogo de insumos:** grupos de materiais em três níveis, substituição e
  descontinuação, preço unitário com cinco casas decimais e importação por CSV
  do catálogo e dos itens de uma ATA, conferida antes de gravar.
- **Notas de empenho:** cinco etapas em ordem fixa (demanda, validação de
  saldo, pré-empenho, envio ao fornecedor, NE emitida), sem pular nenhuma. Só o
  gestor reverte uma etapa, e sempre com justificativa.
- **Saldo confiável:** o saldo é sempre calculado a partir das NEs, nunca
  digitado nem armazenado. Cada ATA mostra o disponível, o reservado e o
  empenhado, por insumo.
- **Notas fiscais:** toda NF fica vinculada a uma NE, com conferência,
  devolução, quarentena e liberação, e cada NE mostra o que ainda falta
  receber.

**Governança**

- **Histórico imutável:** toda alteração é registrada na mesma transação que a
  própria alteração, e o banco recusa atualizar ou apagar uma linha do
  histórico.
- **Rastreio do insumo:** acompanhe o ciclo completo de um insumo e o histórico
  de qualquer ATA, NE ou NF.
- **Relatórios e exportações:** quatro relatórios em CSV ou PDF, como estavam
  em uma data de referência, e exportação em todas as listas, com os seus
  filtros.
- **Notificações:** avisos de ATAs no sino do cabeçalho e um resumo por e-mail,
  diário ou semanal, conforme cada membro escolher.

**Acesso e segurança**

- **Três perfis:** o `gestor` conduz o ciclo e a equipe, o `servidor` trabalha
  no dia a dia e o `auditor` vê tudo sem alterar nada.
- **Login:** contas locais com rotação do refresh token e bloqueio por
  tentativas, ou o provedor de identidade da organização via OIDC. Os membros
  entram por convite.
- **Garantido no servidor:** cada endpoint confere as permissões, a aplicação
  se conecta com um papel restrito no banco e as requisições têm limite de
  taxa.

## Como funciona

```mermaid
flowchart LR
    ATA["ATA de Registro de Preços"] --> NE["Nota de Empenho<br/>5 etapas"]
    NE --> NF["Nota Fiscal<br/>conferência"]
    NF --> C["Conclusão"]
    NE -. "reserva e empenha" .-> S[("Saldo<br/>calculado das NEs")]
    ATA -. "valor contratado" .-> S
```

Uma NF sempre pertence a uma NE e chega à ATA por meio dela. A NE reserva saldo
no pré-empenho e o empenha quando é emitida. Os dados dos outros sistemas da
organização, como DOMS e e-Publica, entram por importação de CSV: o SIGI não faz
chamadas em tempo real a eles.

```text
navegador → Caddy (produção) → Next.js → FastAPI → PostgreSQL 16
```

## Tecnologias

| Camada | Tecnologia |
| --- | --- |
| Backend | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic |
| Banco | PostgreSQL 16, com papéis separados para o dono e para a aplicação |
| Frontend | Next.js (App Router), React, TypeScript, Tailwind CSS |
| Autenticação | Access token JWT RS256 com refresh token httpOnly, OIDC |
| Execução | Docker Compose, no servidor da própria organização |
| Qualidade | pytest em PostgreSQL real, Vitest, Playwright em Chromium, Firefox e WebKit, pre-commit, gitleaks, SonarQube |

## Primeiros passos

Pré-requisito: [Docker](https://docs.docker.com) com Docker Compose.

```bash
git clone https://github.com/isaacgraper/sigi.git
cd sigi
cp .env.example .env
docker compose up --build
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.cli seed-dev-admin
```

Abra <http://localhost:3000> e entre com `admin@sc.gov.br` / `admin`. Esse
gestor só existe em desenvolvimento (`APP_ENV=development`).

Para ter dados fictícios nas telas (grupos, insumos, fornecedores, ATAs em
vários estados, itens, aditivos e reajustes), carregue a amostra de
demonstração. Ela também cria `servidor@sc.gov.br` / `servidor` e
`auditor@sc.gov.br` / `auditor`, roda uma vez só e também só em
desenvolvimento:

```bash
docker compose exec backend python -m app.cli seed-demo
```

Depois de atualizar o código, rode `alembic upgrade head` de novo: o container
não aplica migrations sozinho.

### Em produção

Em produção, o primeiro gestor é criado pela linha de comando com
`python -m app.cli bootstrap-gestor`, e os demais membros são convidados pela
tela Membros. O [`docs/process/deploy-vps.md`](docs/process/deploy-vps.md)
explica a implantação em servidor atrás do Caddy e o deploy automático, e o
[`docs/GETTING-STARTED.md`](docs/GETTING-STARTED.md) explica o primeiro gestor,
o contato de suporte e o proxy.

### Desenvolvimento

Pré-requisitos: Python 3.12, [Poetry](https://python-poetry.org) 2.x, Node.js
22 e um PostgreSQL 16 (o do Docker Compose serve).

```bash
# Backend
cd backend
poetry sync --all-groups
poetry run pre-commit install --install-hooks \
    --hook-type pre-commit --hook-type commit-msg --hook-type pre-push

# Frontend
cd frontend
npm ci
npm run dev        # http://localhost:3000, com a API em http://localhost:8000
```

| Tarefa | Comando |
| --- | --- |
| Testes do backend | `poetry run pytest` |
| Cobertura (mínimo 70%) | `poetry run pytest --cov=app --cov-fail-under=70` |
| Lint e formatação | `poetry run ruff check .` · `poetry run ruff format .` |
| Todas as verificações | `poetry run pre-commit run --all-files` |
| Testes unitários do frontend | `npm run test` |
| Testes ponta a ponta | `npm run test:e2e` (com a API e o frontend rodando) |

Os testes do backend usam um PostgreSQL real: exporte `TEST_DATABASE_URL_ADMIN`
ou deixe sem definir para o `testcontainers` subir um com Docker. Variáveis de
ambiente, testes e deploy estão no [`SETUP.md`](SETUP.md).

## Documentação

| Onde | O que tem |
| --- | --- |
| [`docs/`](docs/README.md) | O mapa da documentação e a ordem de leitura para quem chega |
| [`docs/product/glossary.md`](docs/product/glossary.md) | O vocabulário do domínio. Comece por aqui |
| [`docs/specs/`](docs/specs) | Especificações com critérios de aceite. Nada é implementado sem uma spec aprovada |
| [`docs/architecture/adr/`](docs/architecture/adr) | Decisões de arquitetura e os seus motivos |
| [`DESIGN.md`](DESIGN.md) | Identidade visual e padrões de tela |
| [Documentação da API](https://isaacgraper.github.io/sigi/) | O OpenAPI do backend no Swagger UI |
| [`CHANGELOG.md`](CHANGELOG.md) | O que mudou em cada versão |
| [`docs/presentations/`](docs/presentations) | A apresentação do Demo Day, em PDF e PowerPoint |

## Contribuição

Nenhuma mudança entra em produção sem Pull Request revisado. A `main` recebe
apenas releases, e todo o trabalho é integrado na `dev`:

1. Parta da `dev` atualizada: `git checkout dev && git pull origin dev`
2. Crie uma branch com o nome do trabalho: `git checkout -b add/minha-feature-spec-0001`
3. Faça commits atômicos: `git commit -m "feat: minha feature [SPEC-0001]"`
4. Envie a branch: `git push -u origin HEAD`
5. Abra um Pull Request **para a `dev`**

Leia o [guia de contribuição](CONTRIBUTING.md) antes do primeiro PR. O modelo de
branches e o processo de release estão em
[`docs/process/branching-and-releases.md`](docs/process/branching-and-releases.md).
Termos do domínio como ATA, NE, NF, saldo e insumo ficam em português no código,
no banco e na tela.

---

<p align="center">
  Feito por <strong>Isaac Kleimmann Graper</strong> · 2026
</p>
