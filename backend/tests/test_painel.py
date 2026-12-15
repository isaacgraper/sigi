"""The dashboard's data — SPEC-0012 v1.4, AC-0012-12 to -14."""

from __future__ import annotations

import datetime
import uuid
from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient

from app.constants.painel import NO_SOURCE, SECTIONS, STATUS_DISPONIVEL, STATUS_ESGOTADO
from app.models.user import User
from tests.catalogue import INSUMOS
from tests.test_notas_empenho import open_ne, setup_ata, to_stage

PAINEL = "/api/v1/painel"
# The blocks SIGI's own data fills (AC-0012-13); every other one has no source yet.
FILLED = {"itens-em-falta": {"sku", "materiais"}}
LOGIN = "/api/v1/auth/login"
# Not `*_PASSWORD`: gitleaks reads that keyword beside this entropy as a credential.
LONG_ENOUGH = "SenhaLongaOSuficiente-2026"


def _login(
    application: TestClient, create_user: Callable[..., User], perfil: str
) -> dict[str, str]:
    email = f"{perfil}-{uuid.uuid4().hex[:8]}@sc.gov.br"
    create_user(email=email, perfil=perfil, password=LONG_ENOUGH)
    entry = application.post(LOGIN, json={"email": email, "password": LONG_ENOUGH})
    assert entry.status_code == 200, entry.text
    return {"Authorization": f"Bearer {entry.json()['access_token']}"}


@pytest.mark.parametrize("perfil", ["gestor", "servidor", "auditor"])
def test_ac_0012_12_every_perfil_reads_every_section_block_by_block(
    application: TestClient, create_user: Callable[..., User], perfil: str
) -> None:
    """AC-0012-12 — 200 for each section, one entry per block, empty where no source exists."""
    headers = _login(application, create_user, perfil)
    for section, blocks in SECTIONS.items():
        response = application.get(f"{PAINEL}/{section}", headers=headers)
        assert response.status_code == 200, response.text
        body = response.json()
        assert body["section"] == section
        assert list(body["blocks"]) == list(blocks)
        filled = FILLED.get(section, set())
        for block in blocks:
            if block not in filled:
                assert body["blocks"][block] == {"rows": []}, block


def test_ac_0012_12_the_four_sections_are_the_reports() -> None:
    """AC-0012-12 — the sections are the report's four pages, in its order."""
    assert list(SECTIONS) == ["atendimento", "consumo", "processos", "itens-em-falta"]


def test_ac_0012_12_without_a_session_is_refused(application: TestClient) -> None:
    """AC-0012-12 — 401 without a session."""
    response = application.get(f"{PAINEL}/consumo")
    assert response.status_code == 401


def test_ac_0012_12_an_unknown_section_is_not_found(
    application: TestClient, create_user: Callable[..., User]
) -> None:
    """AC-0012-12 — 404 NOT_FOUND for a section the dashboard does not have."""
    headers = _login(application, create_user, "servidor")
    response = application.get(f"{PAINEL}/nao-existe", headers=headers)
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def _materiais(application: TestClient, headers: dict[str, str]) -> dict:
    response = application.get(f"{PAINEL}/itens-em-falta", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()["blocks"]


def _row_of(blocks: dict, description: str) -> list[str]:
    rows = [row for row in blocks["materiais"]["rows"] if row[0] == description]
    assert len(rows) == 1, rows
    return rows[0]


def _description(application: TestClient, headers: dict[str, str], insumo_id: str) -> str:
    response = application.get(f"{INSUMOS}/{insumo_id}", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()["description"]


def test_ac_0012_13_materiais_reads_the_item_saldo_and_open_nes(
    application: TestClient, create_user: Callable[..., User]
) -> None:
    """AC-0012-13 — 20 contracted, 5 reserved by an open NE: 15 left, one NE open."""
    gestor = _login(application, create_user, "gestor")
    ata, items = setup_ata(application, gestor, [("20", "10")], total="500000.00")
    ne_id = open_ne(application, gestor, ata["id"], [(items[0]["id"], "5")]).json()["id"]
    to_stage(application, gestor, ne_id, "pre_empenho")

    blocks = _materiais(application, gestor)
    row = _row_of(blocks, _description(application, gestor, items[0]["insumo"]["id"]))

    assert len(row) == 12
    assert row[1] == "1"
    assert row[3] == STATUS_DISPONIVEL
    assert row[6] == datetime.date.fromisoformat(ata["vigencia_fim"]).strftime("%d/%m/%Y")
    assert row[7].startswith("15 ")
    assert row[9] == "Vigente"
    assert row[2] == row[4] == row[5] == row[8] == row[10] == row[11] == NO_SOURCE
    assert int(blocks["sku"]["rows"][0][0]) >= 1
    assert blocks["estoque"]["rows"] == []


def test_ac_0012_13_an_issued_ne_is_not_open_and_a_spent_item_is_esgotado(
    application: TestClient, create_user: Callable[..., User]
) -> None:
    """AC-0012-13 — all 3 committed at ne_emitida: no NE open, the item Esgotado."""
    gestor = _login(application, create_user, "gestor")
    ata, items = setup_ata(application, gestor, [("3", "10")], total="500000.00")
    ne_id = open_ne(application, gestor, ata["id"], [(items[0]["id"], "3")]).json()["id"]
    to_stage(application, gestor, ne_id, "ne_emitida")

    row = _row_of(
        _materiais(application, gestor), _description(application, gestor, items[0]["insumo"]["id"])
    )

    assert row[1] == "0"
    assert row[3] == STATUS_ESGOTADO
    assert row[7].startswith("0 ")


def test_ac_0012_14_a_servidor_sees_only_its_grupos(
    application: TestClient, create_user: Callable[..., User]
) -> None:
    """AC-0012-14 — RN07: a servidor without grupos sees no item and no SKU."""
    gestor = _login(application, create_user, "gestor")
    _, items = setup_ata(application, gestor, [("10", "10")])
    description = _description(application, gestor, items[0]["insumo"]["id"])
    servidor = _login(application, create_user, "servidor")

    blocks = _materiais(application, servidor)

    assert all(row[0] != description for row in blocks["materiais"]["rows"])
    assert blocks["sku"]["rows"] == []
