<p align="center">
  <img src="docs/assets/banner.png" alt="SIGI" width="720">
</p>

<p align="center">Supply governance for public organizations.</p>

<p align="center"><strong>English</strong> · <a href="README.pt-BR.md">Português</a></p>

SIGI traces every supply item from price agreement to delivery. Track budget
commitments and invoices against each agreement, see the balance before you buy,
and keep an audit trail nobody can rewrite. One installation serves one
organization, on its own infrastructure.

## Key Capabilities

- **Traceability:** agreement, commitment, invoice and delivery, linked end to end.
- **Calculated balance:** derived from the commitments, never typed in.
- **Controlled workflow:** fixed stages, reverted only by a manager with a reason.
- **Audit trail:** every change recorded, and history can't be edited or deleted.
- **Reports:** every list as CSV or PDF, on any reference date.

## Quick Start

Requires Docker.

```bash
cp .env.example .env
docker compose up --build
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.cli seed-dev-admin
```

Open <http://localhost:3000> and sign in as `admin@sc.gov.br` / `admin` (development only).
See [Deployment](docs/process/deploy-vps.md) for running it on a server.

## Documentation

- [Documentation index](docs/README.md) - every document in the repository.
- [Architecture](docs/architecture/overview.md) - components, stack and how they fit.
- [Data model](docs/architecture/data-model.md) - agreements, commitments, invoices and balances.
- [API reference](https://isaacgraper.github.io/sigi/) - endpoints and schemas.
- [Glossary](docs/product/glossary.md) - the terms SIGI uses.
- [Changelog](CHANGELOG.md)

## Support

Open an issue at [github.com/isaacgraper/sigi/issues](https://github.com/isaacgraper/sigi/issues).

## Contributing

See [Contributing](CONTRIBUTING.md). Pull requests go to `dev`.

## License

No license yet.
