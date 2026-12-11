<p align="center">
  <img src="docs/assets/banner.pt-BR.png" alt="SIGI" width="720">
</p>

<p align="center">Governança de insumos para organizações públicas.</p>

<p align="center"><a href="README.md">English</a> · <strong>Português</strong></p>

O SIGI rastreia cada insumo da ATA à entrega. Acompanhe notas de empenho e
notas fiscais de cada ATA, veja o saldo antes de comprar e mantenha uma trilha de
auditoria que ninguém consegue reescrever. Cada instalação atende uma
organização, na infraestrutura dela.

## Principais Recursos

- **Rastreabilidade:** ATA, NE, NF e entrega ligadas de ponta a ponta.
- **Saldo calculado:** derivado dos empenhos, nunca digitado.
- **Fluxo controlado:** etapas fixas, revertidas só por um gestor com justificativa.
- **Trilha de auditoria:** toda mudança registrada, e o histórico não pode ser editado nem apagado.
- **Relatórios:** toda lista em CSV ou PDF, em qualquer data de referência.

## Início Rápido

Requer Docker.

```bash
cp .env.example .env
docker compose up --build
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.cli seed-dev-admin
```

Abra <http://localhost:3000> e entre com `admin@sc.gov.br` / `admin` (só em desenvolvimento).
Veja [Instalação e Deploy](SETUP.md) para rodar em um servidor.

## Documentação

- [Índice da documentação](docs/README.md) - todos os documentos do repositório.
- [Arquitetura](docs/architecture/overview.md) - componentes, stack e como se ligam.
- [Modelo de dados](docs/architecture/data-model.md) - ATAs, empenhos, notas fiscais e saldos.
- [Referência da API](https://isaacgraper.github.io/sigi/) - endpoints e schemas.
- [Glossário](docs/product/glossary.md) - os termos que o SIGI usa.
- [Changelog](CHANGELOG.md)

## Suporte

Abra uma issue em [github.com/isaacgraper/sigi/issues](https://github.com/isaacgraper/sigi/issues).

## Contribuição

Veja [Contribuição](CONTRIBUTING.md). Pull requests vão para `dev`.

## Licença

Ainda sem licença.
