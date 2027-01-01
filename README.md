# api-controle-clientes

API em FastAPI para cadastrar clientes e ordens de serviço, com login por JWT.

[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue)](LICENSE)

> Projeto de estudo. Leia as [limitações](#limitações-conhecidas) antes de publicar na internet.

## Demo

Não há versão publicada. Rodando localmente, a documentação interativa fica em http://localhost:8000/docs.

## Instalação

Requer Python 3.12.

```bash
git clone https://github.com/WallanDavid/api-controle-clientes
cd api-controle-clientes
python -m venv venv
source venv/bin/activate      # no Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m app.create_db       # cria o banco app.db
uvicorn app.main:app --reload
```

## Uso

Em http://localhost:8000/docs, crie um usuário em `POST /users/register`, clique em **Authorize** e entre com ele. Depois disso, as outras rotas ficam liberadas.

Pelo terminal:

```bash
curl -X POST http://localhost:8000/users/register \
  -H "Content-Type: application/json" \
  -d '{"username": "ana", "password": "troque-esta-senha"}'

curl http://localhost:8000/users/login -d "username=ana&password=troque-esta-senha"

curl http://localhost:8000/clientes/ \
  -H "Authorization: Bearer SEU_TOKEN" -H "Content-Type: application/json" \
  -d '{"nome": "Maria", "email": "maria@exemplo.com", "telefone": "27 99999-0000"}'
```

| Método | Rota | O que faz |
|---|---|---|
| `POST` | `/users/register` | Cria um usuário |
| `POST` | `/users/login` | Devolve o token, válido por 15 minutos |
| `GET` e `POST` | `/clientes/` | Lista e cria clientes |
| `GET` | `/ordens/` | Lista as ordens de serviço |
| `POST` | `/ordens/?cliente_id=1` | Cria uma ordem para o cliente |

Cada usuário vê só os próprios clientes e ordens.

## Arquitetura

```text
app/
  main.py        monta a aplicação
  routers/       rotas de usuários, clientes e ordens
  auth.py        senhas com bcrypt e criação do token
  models.py      tabelas em SQLAlchemy
  schemas.py     formato das entradas e saídas
  database.py    conexão com o SQLite
  create_db.py   cria as tabelas
```

## Limitações conhecidas

- **A chave que assina os tokens está fixa em `app/auth.py`.** Como o código é público, qualquer pessoa pode forjar um token. Troque-a antes de publicar.
- Ainda não é possível editar nem apagar clientes e ordens.
- Cadastrar um e-mail repetido devolve erro 500.
- Não há testes automatizados nem imagem Docker.

## Licença

[MIT](LICENSE)
