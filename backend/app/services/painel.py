"""The dashboard's read model: the stakeholders' CAME report (SPEC-0012).

"Itens em falta" reads SIGI's own ATAs, items, NEs and saldo (AC-0012-13), inside
the caller's RN07 scope (AC-0012-14). Every other block answers with no rows,
because its source does not exist yet (SPEC-0012 §3): no DOMS import and no
processo licitatório. Estoque stays empty: it is the DOMS snapshot, never saldo
(invariant 5). The block ids are `app.constants.painel.SECTIONS`.
"""

from __future__ import annotations

import decimal

from sqlalchemy.orm import Session

from app.constants.notas_empenho import NE_IN_PROGRESS
from app.constants.painel import NO_SOURCE, SECTIONS, STATUS_DISPONIVEL, STATUS_ESGOTADO
from app.models.user import User
from app.repositories import insumo as insumo_repo
from app.repositories import item_ata as item_repo
from app.repositories import nota_empenho as ne_repo
from app.services import insumos, saldo
from app.services.errors import SectionNotFound

Rows = list[list[str]]


def read(session: Session, section: str, actor: User) -> dict[str, Rows]:
    """Return every block of `section` with its rows (AC-0012-12).

    Raises:
        SectionNotFound: when the dashboard has no such section.
    """
    blocks = SECTIONS.get(section)
    if blocks is None:
        raise SectionNotFound()
    rows: dict[str, Rows] = {block: [] for block in blocks}
    if section == "itens-em-falta":
        rows.update(_itens_em_falta(session, actor))
    return rows


def _itens_em_falta(session: Session, actor: User) -> dict[str, Rows]:
    scope = insumos.scope_of(session, actor)
    _, total = insumo_repo.list_insumos(
        session,
        page=1,
        size=1,
        query=None,
        grupo_ids=scope,
        discontinued=False,
        substituted=None,
    )
    pairs = item_repo.active_with_ata(session)
    atas = {item.id: ata for item, ata in pairs}
    positions = [
        p
        for p in saldo.items_saldo(session, [item for item, _ in pairs])
        if insumos.visible(scope, p.insumo)
    ]
    # An NE still open is one that has not reached ne_emitida and was not cancelled.
    open_nes = ne_repo.count_by_item_in(session, [p.item.id for p in positions], NE_IN_PROGRESS)
    materiais = [
        [
            p.insumo.description,
            str(open_nes.get(p.item.id, 0)),
            NO_SOURCE,
            STATUS_ESGOTADO if p.esgotado else STATUS_DISPONIVEL,
            NO_SOURCE,
            NO_SOURCE,
            atas[p.item.id].vigencia_fim.strftime("%d/%m/%Y"),
            f"{_quantity(p.quantidade_disponivel)} {p.insumo.unit}",
            NO_SOURCE,
            atas[p.item.id].status.capitalize(),
            NO_SOURCE,
            NO_SOURCE,
        ]
        for p in positions
    ]
    return {"sku": [[str(total)]] if total else [], "materiais": materiais}


def _quantity(value: decimal.Decimal) -> str:
    """A quantity in pt-BR, without trailing zeros: 1.234,5."""
    text = f"{value.normalize():,f}"
    whole, _, fraction = text.partition(".")
    whole = whole.replace(",", ".")
    return f"{whole},{fraction}" if fraction else whole
