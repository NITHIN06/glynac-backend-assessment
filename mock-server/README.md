# Mock Customer API Server

A lightweight Flask-based mock server that serves customer data from a local JSON file.

## What This Project Does

This project exposes REST endpoints to:

- Check service health.
- Fetch a paginated list of customers.
- Fetch a single customer by `customer_id`.

Customer records are read from `data/customers.json` on request, making it useful for frontend/API integration testing, demos, and local development without a real database.

## Tech Stack

- Python 3.10+
- Flask 3.1.3
- JSON file storage (`data/customers.json`)
- Docker (optional containerized run)

## Project Structure

```text
mock-server/
├── main.py
├── requirements.txt
├── Dockerfile
└── data/
    └── customers.json
```

## API Endpoints

### 1) Health Check

- Method: `GET`
- Path: `/api/health`

Example:

```bash
curl http://127.0.0.1:5000/api/health
```

### 2) Get Customers (Paginated)

- Method: `GET`
- Path: `/api/customers`
- Query params:
  - `page` (default: `1`, must be `>= 1`)
  - `limit` (default: `10`, must be `>= 1`)

Example:

```bash
curl "http://127.0.0.1:5000/api/customers?page=1&limit=5"
```

Response shape:

```json
{
  "data": [],
  "total": 22,
  "page": 1,
  "limit": 5
}
```

### 3) Get Customer by ID

- Method: `GET`
- Path: `/api/customers/<customer_id>`

Example:

```bash
curl http://127.0.0.1:5000/api/customers/CUST0001
```

If not found, API returns `404` with:

```json
{
  "error": "Customer not found"
}
```

## Local Setup (Virtual Environment)

### Prerequisites

- Python 3.10 or newer
- `pip`

### Steps (Linux/macOS)

```bash
cd mock-server
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Steps (Windows PowerShell)

```powershell
cd mock-server
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run the Project Locally

From the project root:

```bash
python main.py
```

Server starts on:

- `http://0.0.0.0:5000`
- Access from local browser/curl: `http://127.0.0.1:5000`

## Run with Docker

### Build image

```bash
docker build -t mock-server:latest .
```

### Run container

```bash
docker run --rm -p 5000:5000 mock-server:latest
```

Test:

```bash
curl http://127.0.0.1:5000/api/health
```

## Error Handling Implemented

The app includes custom and global handlers for:

- Missing data file (`DataNotFoundError`)
- Invalid JSON format (`DataFormatError`)
- Generic data service errors (`DataServiceError`)
- Bad request values (`ValueError`)
- Unexpected runtime errors (`Exception`)

## Notes

- Data is currently static and file-based, not persisted through a database.
- The service reads from `data/customers.json` for each request.
- Default pagination limit is `10`.

## Dependencies

Installed via `requirements.txt`:

- Flask
- Werkzeug
- Jinja2
- click
- blinker
- itsdangerous
- MarkupSafe
