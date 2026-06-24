# Questão 05 — Execução Local e Deploy em Produção

## Pré-requisitos

| Ferramenta                                     | Versão mínima |
| ---------------------------------------------- | --------------- |
| Docker                                         | 24+             |
| Docker Compose                                 | 2.24+           |
| Python*(opcional, testes locais sem Docker)* | 3.12+           |

---

## Execução Local

### 1. Clonar o repositório

```bash
git clone https://github.com/<seu-usuario>/shipay-challenge.git
cd shipay-challenge
```

### 2. Subir o ambiente com Docker Compose

```bash
docker compose up --build
```

O Compose irá:

1. Subir um container **PostgreSQL 16** e aplicar o DDL automaticamente via `docker-entrypoint-initdb.d`.
2. Aguardar o banco ficar saudável (*healthcheck*).
3. Subir a **API FastAPI** na porta `8000`.

### 3. Verificar a API

```bash
# Health check
curl http://localhost:8000/health

# Documentação interativa (Swagger UI)
http://localhost:8000/docs
```

### 4. Rodar os testes

Os testes usam **SQLite em memória** — não é necessário o banco Postgres rodando.

```bash
cd api
pip install -r requirements.txt
pytest tests/ -v
```

---

## Deploy em Produção

### Estratégia recomendada: AWS ECS (Fargate) + RDS PostgreSQL

```
┌─────────────┐     HTTPS      ┌───────────────────────┐
│  CloudFront  │ ─────────────▶ │  Application Load     │
│  (opcional)  │               │  Balancer (ALB)       │
└─────────────┘               └──────────┬────────────┘
                                         │
                              ┌──────────▼────────────┐
                              │  ECS Fargate Service   │
                              │  (API Container)       │
                              └──────────┬────────────┘
                                         │
                              ┌──────────▼────────────┐
                              │  RDS PostgreSQL        │
                              │  (Multi-AZ)            │
                              └───────────────────────┘
```

### Passo a passo

#### 1. Build e push da imagem Docker

```bash
# Autenticar no ECR
aws ecr get-login-password --region us-east-1 \
  | docker login --username AWS --password-stdin <account_id>.dkr.ecr.us-east-1.amazonaws.com

# Build e push
docker build -t shipay-api ./api
docker tag shipay-api:latest <account_id>.dkr.ecr.us-east-1.amazonaws.com/shipay-api:latest
docker push <account_id>.dkr.ecr.us-east-1.amazonaws.com/shipay-api:latest
```

#### 2. Variáveis de ambiente sensíveis

Armazene no **AWS Secrets Manager** ou **Parameter Store** e injete na task definition do ECS:

```json
{
  "secrets": [
    {
      "name": "DATABASE_URL",
      "valueFrom": "arn:aws:secretsmanager:us-east-1:<account_id>:secret:shipay/db-url"
    }
  ]
}
```

#### 3. Pipeline CI/CD sugerido (GitHub Actions)

```yaml
on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: pip install -r api/requirements.txt
      - run: pytest api/tests/ -v

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: us-east-1
      - run: |
          docker build -t shipay-api ./api
          docker tag shipay-api:latest <ecr_uri>:latest
          docker push <ecr_uri>:latest
          aws ecs update-service --cluster shipay --service api --force-new-deployment
```

#### 4. Migrações de banco em produção

Execute as migrações **antes** de atualizar o serviço, usando um ECS Task de inicialização separado ou via pipeline CI/CD, garantindo *zero downtime*.

---

## Variáveis de Ambiente

| Variável        | Descrição                  | Padrão (local)                                            |
| ---------------- | ---------------------------- | ---------------------------------------------------------- |
| `DATABASE_URL` | Connection string PostgreSQL | `postgresql+psycopg2://postgres:postgres@db:5432/shipay` |
