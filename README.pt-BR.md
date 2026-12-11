<p align="center">
  <a href="README.md">English</a> · <strong>Português</strong>
</p>

![SIGI: cada insumo rastreado da ATA à entrega](docs/assets/banner.pt-BR.png)

# SIGI – Governança de Insumos para Organizações Públicas

Plataforma para rastrear cada insumo da ATA à entrega. Acompanhe as notas de
empenho e as notas fiscais de cada ATA, veja o saldo antes de comprar e mantenha
um histórico de auditoria que ninguém consegue reescrever. Feita para uma única
organização e instalada na infraestrutura dela.

<p align="center">
  <a href="docs/process/test-walkthrough.mp4">
    <img src="docs/assets/walkthrough.gif" alt="Demonstração do SIGI: login, painel, ATAs e seu saldo, notas de empenho, registro de nota fiscal, histórico e relatórios" width="880">
  </a>
</p>

## Principais Recursos

- **Rastreio de Ponta a Ponta:** Acompanhe cada insumo da ATA à nota de empenho, à nota fiscal e à entrega
- **Saldo Confiável:** O saldo é sempre calculado a partir das NEs, nunca digitado, então não se desencontra
- **Fluxo Controlado:** Cinco etapas de NE em ordem fixa, revertidas só pelo gestor e sempre com justificativa
- **Histórico Imutável:** Toda alteração é registrada na mesma transação, e o banco recusa editar ou apagar o histórico
- **Feito para uma Organização:** Uma instalação por organização, com login pelo provedor de identidade dela
- **Relatórios e Exportações:** Quatro relatórios, e todas as listas, em CSV ou PDF, como estavam em qualquer data de referência

## Início Rápido

Rode o SIGI localmente com Docker:

```bash
git clone https://github.com/isaacgraper/sigi.git && cd sigi
cp .env.example .env
docker compose up --build
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.cli seed-dev-admin
```

Abra <http://localhost:3000> e entre com `admin@sc.gov.br` / `admin` (só em desenvolvimento).
Para dados de exemplo, rode `docker compose exec backend python -m app.cli seed-demo`.

## Recursos

- 📚 [Documentação](docs/README.md)
- 🔌 [Referência da API](https://isaacgraper.github.io/sigi/)
- 🛠️ [Instalação e Deploy](SETUP.md)
- 🧭 [Roteiro de Testes](docs/process/test-walkthrough.md)
- 📖 [Glossário](docs/product/glossary.md)
- 📝 [Changelog](CHANGELOG.md)

## Suporte

Encontrou um problema ou tem uma dúvida? Abra uma issue: [github.com/isaacgraper/sigi/issues](https://github.com/isaacgraper/sigi/issues)

## Licença

O SIGI ainda não tem uma licença.

## Contribuição

Quer ajudar? Leia o [Guia de Contribuição](CONTRIBUTING.md) para a configuração, o modelo de branches e a convenção de commits. Os Pull Requests vão para a `dev`.
