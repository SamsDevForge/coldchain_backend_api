# Cold Storage Carrier Surveillance API

A FastAPI prototype for one cold-storage vehicle. A driver client submits readings for two storage compartments, the carrier door, and GPS. The API stores records in SQLite, sends live updates to operator clients over WebSockets, and reports stale data or threshold breaches.

## Run locally

Use Python 3.9 or newer. From the repository root, create a virtual environment and activate it for your platform.

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open [Swagger UI](http://127.0.0.1:8000/docs) to submit the sample payload or inspect the schema. [ReDoc](http://127.0.0.1:8000/redoc) provides a read-only reference. Optional CORS and alert defaults are in [`.env.example`](.env.example).

## API at a glance

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Check service liveness |
| POST | `/api/telemetry` | Store a reading and broadcast it |
| GET | `/api/telemetry/latest` | Read the latest telemetry |
| GET | `/api/telemetry/history?limit=10` | Read up to 100 recent records |
| GET | `/api/location` | Read the most recent GPS location |
| GET | `/api/status` | Check freshness and current alerts |
| GET / POST | `/api/parameters` | Read or update compartment thresholds |
| WebSocket | `/ws` | Subscribe to new telemetry |

`GET /health` confirms the API is running. Use `GET /api/status` to check whether telemetry is current.

## Example telemetry

```json
{
  "timestamp": "2026-09-14T12:30:00Z",
  "storage_1": {
    "temperature": 4.2,
    "humidity": 72.5,
    "mq2": 153,
    "mq3": 92,
    "mq135": 210
  },
  "storage_2": {
    "temperature": 5.1,
    "humidity": 69.8,
    "mq2": 160,
    "mq3": 88,
    "mq135": 198
  },
  "carrier": {
    "door_open": false
  },
  "location": {
    "latitude": 18.5204,
    "longitude": 73.8567,
    "accuracy": 8.2
  }
}
```

## Hosting

For a Render web service, use `pip install -r requirements.txt` to build and `uvicorn app.main:app --host 0.0.0.0 --port $PORT` to start. Use a persistent disk and configure the SQLite path accordingly if readings must survive restarts. The prototype routes accept data without authentication, so use a trusted network or add access controls before exposing an instance with real GPS data.
