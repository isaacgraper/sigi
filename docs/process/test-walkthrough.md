# Roteiro de testes do SIGI

Passo a passo para quem vai testar o SIGI pela primeira vez, como gestor. É o
mesmo percurso do vídeo de demonstração, [`test-walkthrough.mp4`](test-walkthrough.mp4).

## Antes de começar

- Ambiente com os dados fictícios carregados (`python -m app.cli seed-demo`, ver `SETUP.md`).
- Contas de teste: `admin@sc.gov.br` / `admin` (gestor), `servidor@sc.gov.br` /
  `servidor` e `auditor@sc.gov.br` / `auditor`.

## Passos

| # | Faça | Resultado esperado |
|---|---|---|
| 1 | Abra `/login`, informe e-mail e senha do gestor e clique em **Entrar**. | Abre o **Painel**, com as quatro abas do relatório CAME. |
| 2 | No menu, clique em **ATAs**. | Aparecem os contadores de vencimento, a lista "Vencimentos e reajustes" e a tabela de ATAs. |
| 3 | Clique na ATA **DEMO-002/2026**. | A página mostra os dados da ATA e o bloco **Saldo**: disponível, empenhado e comprometido, por insumo. |
| 4 | No menu, clique em **Notas de empenho**. | Aparecem os contadores (emitidas, em andamento, total) e a lista de NEs com a etapa de cada uma. |
| 5 | Abra uma NE na etapa **NE emitida**, por exemplo o Processo SEI `00301.000502/2026-31`. | Aparecem as cinco etapas concluídas, os itens com as quantidades recebida e faltante, e o botão **Registrar NF**. |
| 6 | Clique em **Registrar NF**. Preencha número, data de emissão, valor e a quantidade de um item, sem passar do faltante. Clique em **Registrar NF**. | A NF é criada com status **Aguardando**, e a NE passa a mostrar a quantidade recebida. |
| 7 | No menu, clique em **Histórico**. | O registro "NF lançada" aparece no topo, com data, entidade e autor. |
| 8 | No menu, clique em **Relatórios** e exporte um dos quatro em CSV ou PDF. | O arquivo é baixado. |

## Também vale testar

| # | Faça | Resultado esperado |
|---|---|---|
| 9 | Em uma NE em andamento, clique em **Avançar** para a próxima etapa. | A etapa muda, sem pular nenhuma das cinco. |
| 10 | Como gestor, clique em **Reverter etapa** em uma NE e informe a justificativa. | A NE volta uma etapa, e a reversão aparece no Histórico. |
| 11 | Saia e entre como `servidor`. Abra uma NE. | O servidor avança etapas, mas não vê **Reverter etapa**, e o Histórico não aparece no menu. |
| 12 | Saia e entre como `auditor`. | O auditor vê tudo e não encontra nenhum botão de cadastro ou edição. |
