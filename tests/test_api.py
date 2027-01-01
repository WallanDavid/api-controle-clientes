import os
import subprocess
import sys
from datetime import timedelta

import pytest
from jose import jwt

from app.auth import create_access_token

MARIA = {"nome": "Maria", "email": "maria@exemplo.com", "telefone": "27 99999-0000"}


def test_cadastra_e_lista_clientes_e_ordens(api, entrar):
    ana = entrar("ana")
    cliente = api.post("/clientes/", json=MARIA, headers=ana).json()
    assert cliente == MARIA | {"id": cliente["id"]}
    assert api.get("/clientes/", headers=ana).json() == [cliente]

    ordem = api.post(f"/ordens/?cliente_id={cliente['id']}", json={"descricao": "Reparo"}, headers=ana).json()
    assert ordem["status"] == "aberto"
    assert api.get("/ordens/", headers=ana).json() == [ordem]


def test_usuario_nao_acessa_dados_de_outro(api, entrar):
    ana, bia = entrar("ana"), entrar("bia")
    cliente = api.post("/clientes/", json=MARIA, headers=ana).json()
    api.post(f"/ordens/?cliente_id={cliente['id']}", json={"descricao": "Reparo"}, headers=ana)

    assert api.get("/clientes/", headers=bia).json() == []
    assert api.get("/ordens/", headers=bia).json() == []
    resposta = api.post(f"/ordens/?cliente_id={cliente['id']}", json={"descricao": "X"}, headers=bia)
    assert resposta.status_code == 404


def test_email_repetido_devolve_400(api, entrar):
    ana = entrar("ana")
    api.post("/clientes/", json=MARIA, headers=ana)
    resposta = api.post("/clientes/", json=MARIA, headers=ana)
    assert resposta.status_code == 400
    assert resposta.json()["detail"] == "E-mail já cadastrado."
    assert len(api.get("/clientes/", headers=ana).json()) == 1


def test_login_recusa_senha_errada_e_usuario_repetido(api, entrar):
    entrar("ana")
    assert api.post("/users/login", data={"username": "ana", "password": "errada"}).status_code == 401
    assert api.post("/users/register", json={"username": "ana", "password": "outra"}).status_code == 400


@pytest.mark.parametrize("rota", ["/clientes/", "/ordens/"])
def test_recusa_token_ausente_forjado_ou_vencido(api, entrar, rota):
    entrar("ana")
    # Chave que ficava no código até esta correção.
    forjado = jwt.encode({"sub": "ana"}, "wallan-super-chave-secreta", algorithm="HS256")
    vencido = create_access_token({"sub": "ana"}, timedelta(minutes=-1))

    assert api.get(rota).status_code == 401
    for token in (forjado, vencido):
        assert api.get(rota, headers={"Authorization": f"Bearer {token}"}).status_code == 401


@pytest.mark.parametrize("chave", [None, "", "curta"])
def test_nao_inicia_sem_uma_chave_forte(chave):
    env = {k: v for k, v in os.environ.items() if k != "SECRET_KEY"}
    if chave is not None:
        env["SECRET_KEY"] = chave
    processo = subprocess.run([sys.executable, "-c", "import app.main"], env=env, capture_output=True)
    assert processo.returncode != 0
    assert b"Defina a vari" in processo.stderr
