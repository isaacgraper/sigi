<p align="center">
  <strong>English</strong> · <a href="README.pt-BR.md">Português</a>
</p>

![SIGI: every supply item traced from agreement to delivery](docs/assets/banner.png)

# SIGI – Supply Governance for Public Organizations

Platform to trace every supply item from price agreement to delivery. Track
budget commitments and invoices against each agreement, see the balance before
you buy, and keep an audit trail nobody can rewrite. Built for a single
organization and self-hosted on its own infrastructure.

<p align="center">
  <a href="docs/process/test-walkthrough.mp4">
    <img src="docs/assets/walkthrough.gif" alt="SIGI walkthrough: sign-in, dashboard, agreements and their balance, budget commitments, registering an invoice, history and reports" width="880">
  </a>
</p>

## Key Capabilities

- **End-to-End Traceability:** Follow every supply item from price agreement to budget commitment, invoice and delivery
- **A Balance You Can Trust:** The balance is always calculated from the commitments, never typed in, so it can't drift
- **Controlled Workflow:** Five commitment stages in a fixed order, reverted only by a manager and only with a justification
- **Immutable Audit Trail:** Every change is recorded in the same transaction, and the database refuses to edit or delete history
- **Built for One Organization:** One installation per organization, with members signing in through its own identity provider
- **Reports and Exports:** Four reports, and every list, as CSV or PDF, as they stood on any reference date

## Quick Start

Run SIGI locally with Docker:

```bash
git clone https://github.com/isaacgraper/sigi.git && cd sigi
cp .env.example .env
docker compose up --build
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.cli seed-dev-admin
```

Open <http://localhost:3000> and sign in as `admin@sc.gov.br` / `admin` (development only).
For sample data, run `docker compose exec backend python -m app.cli seed-demo`.

## Resources

- 📚 [Documentation](docs/README.md)
- 🔌 [API Reference](https://isaacgraper.github.io/sigi/)
- 🚀 [Deployment Guide](docs/process/deploy-vps.md)
- 📖 [Glossary](docs/product/glossary.md)
- 🎨 [Design System](DESIGN.md)
- 📝 [Changelog](CHANGELOG.md)

## Support

Found a problem or have a question? Open an issue: [github.com/isaacgraper/sigi/issues](https://github.com/isaacgraper/sigi/issues)

## License

SIGI does not have a license yet.

## Contributing

Want to help? Read the [Contributing Guide](CONTRIBUTING.md) for the setup, the branch model and the commit convention. Pull requests go to `dev`.
