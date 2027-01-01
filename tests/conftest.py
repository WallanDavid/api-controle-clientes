import os

os.environ["SECRET_KEY"] = "chave-usada-somente-nos-testes-automatizados"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from app.database import Base, SessionLocal, engine
from app.main import app


@pytest.fixture
def api(tmp_path):
    test_engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}", connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(test_engine)
    SessionLocal.configure(bind=test_engine)
    yield TestClient(app)
    SessionLocal.configure(bind=engine)
    test_engine.dispose()


@pytest.fixture
def entrar(api):
    """Cria um usuário e devolve o cabeçalho de autenticação dele."""

    def _entrar(username):
        credenciais = {"username": username, "password": "senha-de-teste"}
        assert api.post("/users/register", json=credenciais).status_code == 200
        token = api.post("/users/login", data=credenciais).json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return _entrar
