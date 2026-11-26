# SCHEMA

Material de estudo para a prova de autoria: banco, migrations e como alterar o schema.
Fonte: `backend/app/models/` e `backend/migrations/versions/`.

## 1. Tabelas (21)

| Área | Tabela | Para quê |
| --- | --- | --- |
| Acesso | `usuario` | Pessoa que entra no sistema. `perfil` = gestor, servidor ou auditor. `ativo` é coluna calculada de `status` |
| Acesso | `token_credencial` | Tokens de convite e de reset de senha |
| Acesso | `tentativa_login` | Contador de falhas por HMAC do e-mail (lockout) |
| Acesso | `limite_taxa` | Rate limit por origem |
| Acesso | `sessao_familia` | Uma família por login (revogada no logout ou no replay) |
| Acesso | `sessao` | Cada refresh token, guardado só como hash, com `geracao` |
| Auditoria | `historico_movimentacao` | Trilha imutável, particionada por ano (até 2032) |
| ATA | `fornecedor` | Fornecedor, identificado por CNPJ (`cnpj` único) |
| ATA | `ata` | ATA de registro de preços |
| ATA | `ata_aditivo` | Aditivos de valor, prazo ou quantidade |
| ATA | `ata_reajuste` | Pedidos de reajuste |
| Insumos | `grupo_material` | Árvore de 3 níveis (`grupo_pai_id` aponta para a própria tabela) |
| Insumos | `insumo` | Item do catálogo, `sku` único, `substituido_por_id` |
| Insumos | `item_ata` | Insumo dentro de uma ATA, com `quantidade` e `valor_unitario` |
| Insumos | `usuario_grupo_material` | Quais grupos um servidor pode ver (RN07) |
| NE | `nota_empenho` | Cabeçalho da NE, com `status` (5 etapas + cancelada) |
| NE | `item_nota_empenho` | Linhas da NE (um insumo por linha) |
| NF | `nota_fiscal` | Cabeçalho da NF, ligada a uma NE |
| NF | `item_nota_fiscal` | Linhas da NF, cada uma aponta para uma linha da NE |
| Notificações | `notificacao` | Aviso por ATA (único por ATA, motivo e chave) |
| Notificações | `notificacao_leitura` | Quem já leu |
| Notificações | `preferencia_email` | Frequência do resumo por e-mail de cada usuário |

Não existe tabela nem coluna de saldo. Saldo é somado das NEs a cada leitura.

## 2. Relações

```
fornecedor 1─N ata 1─N ata_aditivo
                  1─N ata_reajuste
                  1─N item_ata N─1 insumo N─1 grupo_material
                  1─N nota_empenho 1─N item_nota_empenho N─1 item_ata
                         1─N nota_fiscal 1─N item_nota_fiscal N─1 item_nota_empenho
ata 1─N notificacao 1─N notificacao_leitura N─1 usuario
usuario 1─N sessao_familia 1─N sessao
usuario N─N grupo_material (usuario_grupo_material)
usuario 1─N historico_movimentacao (usuario_id, pode ser nulo)
```

- **A NF não tem `ata_id`.** Liga-se à NE (`nota_fiscal.nota_empenho_id`) e herda a ATA por ali (RN02).
- **A NE não guarda valor.** O valor é a soma de `item_nota_empenho.valor`.
- `historico_movimentacao.entidade_id` não tem chave estrangeira de propósito: aponta para qualquer tabela, e a linha nunca é alterada.

## 3. Convenções do schema

- Toda chave primária é UUID: `id UUID PRIMARY KEY DEFAULT gen_random_uuid()`.
- Nomes de tabela e coluna em português (`ata`, `valor_unitario`, `criado_em`). No Python o atributo pode estar em inglês (`total_value` mapeia a coluna `valor_total`).
- Dinheiro: `NUMERIC(15,2)`. Preço unitário da ATA: `NUMERIC(15,5)`. Quantidade: `NUMERIC(15,3)`.
- Datas e horas: `TIMESTAMPTZ`, gravadas em UTC.
- Regras também no banco, por `CHECK` e trigger. Exemplos: `ck_ata_vigencia (vigencia_fim > vigencia_inicio)`, `ck_item_nota_empenho_valor (valor = round(quantidade * valor_unitario, 2))`.
- A aplicação não tem `DELETE` nas tabelas de negócio: ATA é cancelada, insumo é descontinuado.

## 4. Triggers (a rede de segurança das regras)

| Trigger | Migration | O que impede |
| --- | --- | --- |
| `trg_historico_imutavel` | 0001 | UPDATE ou DELETE em `historico_movimentacao` |
| `trg_sessao_imutavel` | 0001 | Alterar campos protegidos de `sessao` |
| `trg_usuario_ultimo_gestor` | 0001 | Remover o último gestor |
| `tg_item_nota_empenho_da_mesma_ata` (DB2) | 0006 | Item de NE de outra ATA |
| `tg_ata_sem_ne_pendente` (DB4) | 0006 | Encerrar ATA com NE em andamento |
| `tg_nota_empenho_com_itens` (DB7) | 0006 | NE sair de `demanda` sem itens |
| `tg_nota_fiscal_de_ne_emitida` (DB1) | 0007 | NF contra NE que não está `ne_emitida` |
| `tg_nota_fiscal_dentro_do_empenho` | 0007 | NF acima do valor da NE |
| `tg_item_nota_fiscal_do_mesmo_empenho` | 0007 | Linha de NF que aponta para linha de outra NE |

## 5. Migrations (8)

| Arquivo | O que faz |
| --- | --- |
| `0001_baseline` | `usuario`, `token_credencial`, `tentativa_login`, `limite_taxa`, `sessao_familia`, `sessao`, `historico_movimentacao` com partições anuais, `REVOKE` e triggers |
| `0002_registro_funcional` | Coluna `usuario.registro_funcional` e ajuste da anonimização |
| `0003_atas` | `fornecedor`, `ata`, `ata_aditivo`, `ata_reajuste` |
| `0004_ata_sem_rascunho` | Remove o status `rascunho` e aceita CNPJ alfanumérico |
| `0005_insumos` | `grupo_material`, `insumo`, `item_ata`, `usuario_grupo_material`, aditivo de quantidade |
| `0006_notas_empenho` | `nota_empenho`, `item_nota_empenho`, triggers DB2, DB4 e DB7 |
| `0007_notas_fiscais` | `nota_fiscal`, `item_nota_fiscal`, triggers DB1, DB6 e DB14 |
| `0008_notificacoes` | `notificacao`, `notificacao_leitura`, `preferencia_email` |

Cada arquivo tem `upgrade()` (aplica) e `downgrade()` (desfaz), e o `down_revision` encadeia com o anterior.
Cada migration também dá `GRANT` ao papel `sigi_app` só do que ele precisa (ex.: `SELECT, INSERT, UPDATE` e sem `DELETE`).

## 6. Como o Alembic funciona aqui

- Configuração: `backend/alembic.ini` aponta `script_location = migrations`. O `migrations/env.py` usa `database_url_admin` (papel dono) e `target_metadata = Base.metadata` (os models).
- Estado do banco: a tabela `alembic_version` guarda a revisão atual.

```bash
docker compose exec backend alembic upgrade head       # aplica tudo que falta
docker compose exec backend alembic current            # revisão atual
docker compose exec backend alembic history            # lista das migrations
docker compose exec backend alembic check              # os models batem com o banco?
docker compose exec backend alembic revision -m "descricao"                  # migration em branco
docker compose exec backend alembic revision --autogenerate -m "descricao"   # gerada comparando models e banco
```

- `alembic check` é afirmado por um teste da suíte: se um model divergir do schema, a suíte falha.
- `alembic downgrade` está proibido nas permissões do projeto. Para voltar de uma versão ruim, faça uma migration nova.
- Em produção as migrations rodam no deploy (`alembic upgrade head` dentro do container).
- Regra do projeto: migration aditiva. Quem apaga ou reescreve dado sai numa release própria, depois de backup manual.

## 7. Adicionar uma coluna em qualquer entidade (receita genérica)

Exemplo com uma entidade `X` e um campo `campo`:

1. **Migration** nova em `backend/migrations/versions/0009_...py`:
   `op.execute("ALTER TABLE x ADD COLUMN campo TEXT")`, e no `downgrade` o `DROP COLUMN`.
   Se a coluna for obrigatória numa tabela com dados, dê um `DEFAULT`.
2. **Model** em `backend/app/models/x.py`: `campo: Mapped[str | None] = mapped_column("campo", Text)`.
3. **Schema** em `backend/app/schemas/x.py`: campo na entrada, na edição e na saída. Regras de tamanho entram aqui (`Field(max_length=...)`).
4. **Serviço** em `backend/app/services/x.py`: receber e gravar o campo. Se for regra de negócio, valide aqui e lance uma exceção de `services/errors.py`.
5. **API** em `backend/app/api/x.py`: passar o campo do corpo para o serviço e devolvê-lo na resposta.
6. **Frontend:** tipo em `frontend/lib/x/types.ts`, campo no formulário em `frontend/components/x/`, exibição na página de detalhe em `frontend/app/(app)/x/[id]/page.tsx`.
7. **Teste** em `backend/tests/test_x.py`.
8. **Aplicar e conferir:** `alembic upgrade head`, depois `alembic check` e `pytest`.

Se esquecer o passo 1 ou o 2, `alembic check` falha. Esse é o teste que prova a consistência entre model e banco.

## 8. Perguntas que podem cair sobre o schema

- **Por que UUID e não inteiro?** Não expõe ID sequencial nas URLs e na API.
- **Por que dois papéis de banco?** O dono consegue desligar trigger e dar `GRANT`, então a imutabilidade da auditoria só vale se a app conectar como outro papel.
- **Por que a tabela de histórico é particionada?** Cresce sem parar (uma linha por escrita). Partições anuais facilitam retenção e consulta, e a função `criar_particao_historico` replica o trigger em cada partição.
- **Por que a NE tem cabeçalho e linhas?** 27,8% dos empenhos reais cobrem mais de um insumo (ADR-0007).
- **Onde está o saldo?** Não está. É `valor_contratado − valor_reservado − valor_empenhado`, somado de `item_nota_empenho` a cada leitura (ADR-0003).
- **O que impede dado inválido que o código deixe passar?** `CHECK` e triggers das migrations.
- **Como você sabe que o model e o banco estão iguais?** `alembic check`, afirmado por um teste.
