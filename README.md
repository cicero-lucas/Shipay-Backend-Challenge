# Shipay Back-end Challenge

**Stack:** Python 3.12 · FastAPI · SQLAlchemy Core · PostgreSQL · Docker

---

## Estrutura do projeto

```
.
├── database/
│   ├── 1_create_database_ddl.sql       # DDL original do banco
│   └── ER_diagram.png
│
├── sql/
│   ├── questao-01.sql                  # Consulta SQL pura (Q1)
│   └── questao-02.py                   # Consulta SQLAlchemy Expression Language (Q2)
│
├── api/
│   ├── src/
│   │   ├── db/
│   │   │   ├── engine.py               # create_engine + DATABASE_URL
│   │   │   ├── tables.py               # Definição das tabelas (SQLAlchemy Core)
│   │   │   ├── base.py                 # Re-exporta engine, metadata e tabelas
│   │   │   └── session.py              # Dependência Connection para FastAPI
│   │   ├── routers/
│   │   │   ├── roles.py                # GET /roles/{role_id}  (Q3)
│   │   │   └── users.py                # POST /users/          (Q4)
│   │   ├── schemas/
│   │   │   └── schemas.py              # Schemas Pydantic
│   │   └── main.py                     # Entrypoint FastAPI
│   ├── tests/
│   │   ├── conftest.py                 # SQLite in-memory + fixtures compartilhadas
│   │   ├── test_roles.py               # Testes do GET /roles/{role_id}
│   │   └── test_users.py               # Testes do POST /users/
│   ├── pytest.ini
│   ├── requirements.txt
│   └── Dockerfile
│
├── bot/                                # Código original do robô (Q7)
│   ├── settings/config.ini
│   ├── bot.py
│   └── Pipfile
│
├── docs/
│   ├── questao-05-deploy.md            # Execução local e deploy (Q5)
│   ├── questao-06-bug-analysis.md      # Análise do erro de produção (Q6)
│   ├── questao-07-code-review.md       # Code review do bot (Q7)
│   └── questao-08-design-patterns.md   # Design patterns (Q8)
│
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Índice de respostas

| # | Tema | Local |
|---|------|-------|
| 1 | Consulta SQL | [`sql/questao-01.sql`](sql/questao-01.sql) |
| 2 | ORM — SQLAlchemy Expression Language | [`sql/questao-02.py`](sql/questao-02.py) |
| 3 | API REST — GET /roles/{role_id} | [`api/src/routers/roles.py`](api/src/routers/roles.py) |
| 4 | API REST — POST /users/ | [`api/src/routers/users.py`](api/src/routers/users.py) |
| 5 | Execução local e deploy produtivo | [`docs/questao-05-deploy.md`](docs/questao-05-deploy.md) |
| 6 | Análise da falha nos logs de produção | [`docs/questao-06-bug-analysis.md`](docs/questao-06-bug-analysis.md) |
| 7 | Code review do bot | [`docs/questao-07-code-review.md`](docs/questao-07-code-review.md) · [`bot/bot.py`](bot/bot.py) |
| 8 | Design patterns para serviços de terceiros | [`docs/questao-08-design-patterns.md`](docs/questao-08-design-patterns.md) |

---

## Início rápido

```bash
# Sobe API + PostgreSQL
docker compose up --build

# Documentação interativa
open http://localhost:8000/docs
```

## Rodando os testes

```bash
cd api
pip install -r requirements.txt
pytest -v
```

---

## Endpoints

### `GET /roles/{role_id}`

Retorna o papel pelo ID.

```bash
curl http://localhost:8000/roles/1
# {"id": 1, "description": "admin"}
```

### `POST /users/`

Cria um usuário. Senha é opcional — gerada automaticamente se não informada.

```bash
curl -X POST http://localhost:8000/users/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice", "email": "alice@example.com", "role_id": 1}'
```

| Campo | Tipo | Obrigatório |
|-------|------|-------------|
| `name` | string | ✅ |
| `email` | string (e-mail válido) | ✅ |
| `role_id` | integer | ✅ |
| `password` | string | ❌ gerado automaticamente |
