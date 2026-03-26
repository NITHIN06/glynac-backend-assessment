# Pipeline Service

A FastAPI-based data pipeline service that ingests customer records from an external REST API using [dlt (data load tool)](https://dlthub.com/) and persists them into a PostgreSQL database. It also exposes a query API to retrieve the stored customer data.

---

## What It Does

1. **Ingest** — On demand, triggers a dlt pipeline that fetches paginated customer records from a configurable upstream REST API and upserts them into a `customers` table in PostgreSQL.
2. **Query** — Provides paginated list and single-record lookup endpoints to query the ingested customer data.
3. **Health** — Exposes a health-check endpoint for liveness probes.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.13 |
| Web Framework | FastAPI |
| ASGI Server | Uvicorn |
| ORM | SQLAlchemy |
| Data Ingestion | dlt (`dlt[postgres]`) |
| Primary Database | PostgreSQL |
| Local Dev Database | SQLite (automatic fallback) |
| Data Validation | Pydantic (via FastAPI) |
| Containerisation | Docker |

---

## Project Structure

```
pipeline-service/
├── main.py                  # FastAPI app, routes, exception handlers
├── database.py              # SQLAlchemy engine & session factory
├── models/
│   └── customer.py          # Customer ORM model
├── services/
│   └── ingest_service.py    # dlt pipeline logic
├── requirements.txt
└── Dockerfile
```

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/health` | Liveness check — returns `{"status": "ok"}` |
| `POST` | `/api/ingest` | Triggers the dlt ingest pipeline |
| `GET` | `/api/customers` | List customers (paginated) |
| `GET` | `/api/customers/{id}` | Get a single customer by `customer_id` |

### Query Parameters — `GET /api/customers`

| Parameter | Type | Default | Description |
|---|---|---|---|
| `page` | int | `1` | Page number (≥ 1) |
| `limit` | int | `10` | Records per page (≥ 1) |

---

## Prerequisites

- Python **3.13+**
- PostgreSQL instance (or use the SQLite fallback for local development)
- Docker (optional, for containerised deployment)

---

## Local Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd pipeline-service
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./pipeline.db` | SQLAlchemy-compatible database URL |

**SQLite (zero-config local dev)**

No extra configuration needed. A `pipeline.db` file is created automatically on first run.

**PostgreSQL**

```bash
export DATABASE_URL="postgresql://postgres:password@localhost:5432/customer_db"
```

---

## Running the Service

### Development server (with auto-reload)

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production server

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`.

Interactive API docs (Swagger UI): `http://localhost:8000/docs`

---

## Running with Docker

### Build the image

```bash
docker build -t pipeline-service .
```

### Run the container

**With SQLite (local dev)**

```bash
docker run -p 8000:8000 pipeline-service
```

**With PostgreSQL**

```bash
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql://postgres:password@host.docker.internal:5432/customer_db" \
  pipeline-service
```

> **Note:** The ingest pipeline connects to the upstream data source at `http://host.docker.internal:5000/api/` and to PostgreSQL at `postgresql://postgres:password@postgres:5432/customer_db` by default. Update `services/ingest_service.py` to change these connection strings, or externalise them as environment variables.

---

## Ingest Pipeline Details

The `POST /api/ingest` endpoint triggers a dlt pipeline that:

- Fetches customer records from the upstream REST API using **page-number pagination**.
- Applies a **merge / upsert** write disposition keyed on `customer_id`, so re-running ingest is idempotent.
- Returns the number of records processed:

```json
{
  "status": "success",
  "records_processed": 42
}
```

---

## Data Model — `customers`

| Column | Type | Nullable | Description |
|---|---|---|---|
| `customer_id` | VARCHAR(50) | No (PK) | Unique customer identifier |
| `first_name` | VARCHAR(100) | No | |
| `last_name` | VARCHAR(100) | No | |
| `email` | VARCHAR(255) | No | |
| `phone` | VARCHAR(20) | Yes | |
| `address` | TEXT | Yes | |
| `date_of_birth` | DATE | Yes | |
| `account_balance` | DECIMAL(15,2) | Yes | |
| `created_at` | TIMESTAMP | Yes | |

---

## Example Requests

```bash
# Health check
curl http://localhost:8000/api/health

# Trigger ingest
curl -X POST http://localhost:8000/api/ingest

# List customers (page 2, 20 per page)
curl "http://localhost:8000/api/customers?page=2&limit=20"

# Get a specific customer
curl http://localhost:8000/api/customers/CUST-001
```
