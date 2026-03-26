# Customer Data Pipeline Assessment

This repository contains a small end-to-end data pipeline made of two Python services and one PostgreSQL database, orchestrated with Docker Compose.

## What This Project Does

The project demonstrates a common ingestion pattern:

1. A mock API serves customer records from a JSON file.
2. A pipeline service fetches those records using a paginated REST source.
3. The pipeline upserts records into PostgreSQL.
4. The pipeline service exposes query APIs to read ingested customer data.

The mock dataset currently contains 22 customers.

## Architecture Overview

- `mock-server` (Flask, port 5000)
	- Serves static customer data from `mock-server/data/customers.json`.
	- Endpoints: health, list customers (paginated), get customer by ID.
- `pipeline-service` (FastAPI, port 8000)
	- Endpoint to trigger ingest (`POST /api/ingest`) via dlt.
	- Endpoints to query customers from DB (paginated + by ID).
	- Creates SQLAlchemy tables on startup.
- `postgres` (PostgreSQL 16, host port 5438)
	- Stores ingested customer records in `customer_db`.

## Repository Structure

```text
.
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── Dockerfile
│   ├── main.py
│   ├── requirements.txt
│   └── data/customers.json
└── pipeline-service/
		├── Dockerfile
		├── main.py
		├── database.py
		├── requirements.txt
		├── models/customer.py
		└── services/ingest_service.py
```

## Docker Compose Requirements

Install the following before running:

- Docker Engine 24+ (or Docker Desktop with Docker Compose v2)
- Docker Compose v2 (`docker compose` command)
- Free ports on host: `5000`, `8000`, and `5438`

Optional but useful:

- `curl` for endpoint testing

Linux note:

- The ingest code currently calls the mock API using `http://host.docker.internal:5000/api/` from inside `pipeline-service`.
- On some Linux Docker setups, `host.docker.internal` may not resolve by default.
- If ingest fails with host resolution/connection errors, add this to `pipeline-service` in `docker-compose.yml`:

```yaml
extra_hosts:
	- "host.docker.internal:host-gateway"
```

## Run With Docker Compose

From the repository root:

```bash
docker compose up --build -d
```

Check all services:

```bash
docker compose ps
```

View logs (optional):

```bash
docker compose logs -f
```

Stop services:

```bash
docker compose down
```

Stop and remove DB volume too:

```bash
docker compose down -v
```

## Verify The Stack

1. Mock server health:

```bash
curl http://localhost:5000/api/health
```

2. Pipeline service health:

```bash
curl http://localhost:8000/api/health
```

3. Trigger ingestion:

```bash
curl -X POST http://localhost:8000/api/ingest
```

4. Query ingested customers:

```bash
curl "http://localhost:8000/api/customers?page=1&limit=10"
```

5. Query one customer:

```bash
curl http://localhost:8000/api/customers/CUST0001
```

## Service Endpoints Summary

Mock server (`localhost:5000`):

- `GET /api/health`
- `GET /api/customers?page=1&limit=10`
- `GET /api/customers/{customer_id}`

Pipeline service (`localhost:8000`):

- `GET /api/health`
- `POST /api/ingest`
- `GET /api/customers?page=1&limit=10`
- `GET /api/customers/{id}`

## Environment Notes

- `docker-compose.yml` sets:
	- `DATABASE_URL=postgresql://postgres:password@postgres:5432/customer_db`
	- `MOCK_API_BASE_URL=http://mock-server:5000/api/`
- The current ingest implementation in `pipeline-service/services/ingest_service.py` uses hard-coded source and DB credentials.
- Compose still provides a working DB URL for FastAPI query endpoints and table creation.

