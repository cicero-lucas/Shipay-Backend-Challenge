# Shipay Back-end Challenge

**Stack:** Python 3.12 · FastAPI · SQLAlchemy Core · PostgreSQL · Alembic · Docker

---

## Estrutura do projeto

```
.
├── database/
│   ├── 1_create_database_ddl.sql       # DDL original de referência
│   └── ER_diagram.png
│
├── sql/
│   ├── questao-01.sql                  # Consulta SQL pura (Q1)
│   └── questao-02.py                   # Consulta SQLAlchemy Expression Language (Q2)
│
├── api/
│   ├── alembic/
│   │   ├── versions/
│   │   │   ├── 0001_initial_schema.py  # DDL das tabelas
│   │   │   └── 0002_seed_initial_data.py # Roles e claims iniciais
│   │   └── env.py
│   ├── alembic.ini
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
# Sobe API + PostgreSQL, aplica migrations e seed automaticamente
docker compose up --build

# Documentação interativa
open http://localhost:8000/docs
```

> As migrations são aplicadas via `alembic upgrade head` automaticamente antes da API subir.
> O banco já sobe com roles e claims pré-cadastrados.

## Rodando os testes

```bash
cd api
pip install -r requirements.txt
pytest -v
```

Os testes usam SQLite in-memory — não é necessário o banco PostgreSQL rodando.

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

---

## Decisões técnicas

### Migrations com Alembic

O schema é versionado via **Alembic**, executado automaticamente no startup do container antes da API subir.

| Migration | Conteúdo |
|-----------|----------|
| `0001_initial_schema.py` | DDL original fornecido pela Shipay |
| `0002_seed_initial_data.py` | Roles e claims iniciais para demonstração |

Comandos úteis:

```bash
cd api

# Aplicar todas as migrations
alembic upgrade head

# Reverter a última migration
alembic downgrade -1

# Ver histórico
alembic history
```

O Alembic não era obrigatório para o desafio — o schema é fixo. Foi adicionado por ser o padrão de mercado em projetos FastAPI + SQLAlchemy, tornando o schema auditável, reversível e pronto para evoluir sem `DROP/CREATE`.
