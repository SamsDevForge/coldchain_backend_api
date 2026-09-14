# Cold Storage Carrier Surveillance Backend

This is a simple FastAPI backend prototype for a single-vehicle Cold Storage Carrier Surveillance system. It accepts telemetry from a Driver App via a REST endpoint, stores it in an SQLite database, and broadcasts it to an Operator App via WebSockets in real-time.

## Tech Stack
- Python 3.9+
- FastAPI
- Pydantic
- SQLAlchemy + SQLite
- Uvicorn
- WebSockets

## Setup and Running Locally

1. **Clone the repository and navigate to it.**
2. **Create a virtual environment (optional but recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Environment Variables:**
   Copy `.env.example` to `.env` and adjust settings as necessary (e.g., alert thresholds, CORS).
   ```bash
   cp .env.example .env
   ```
5. **Run the server:**
   ```bash
   uvicorn app.main:app --reload
   ```
   The backend will be available at `http://127.0.0.1:8000`.

## API Documentation
Once the server is running, visit:
- **Swagger UI:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

## Endpoints

### HTTP REST
- **POST `/api/telemetry`**: Upload new telemetry data (used by Driver App).
- **GET `/api/telemetry/latest`**: Fetch the most recent telemetry record.
- **GET `/api/telemetry/history?limit=10`**: Fetch recent telemetry history.
- **GET `/api/location`**: Fetch the latest GPS location.
- **GET `/api/status`**: Fetch the system status and basic alerts (e.g., temperature high, door open, data stale).
- **GET `/health`**: Health check endpoint.

### WebSocket
- **WS `/ws`**: Connect to receive live telemetry updates as soon as they are posted. No polling required (used by Operator App).

## Data Format Example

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

## Deployment to Render

1. Create a **Web Service** on Render.
2. Connect your Git repository.
3. Configure the following:
   - **Environment**: Python
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Set any required Environment Variables in the Render dashboard (e.g., `CORS_ORIGINS`).
5. Render will automatically provision an ephemeral disk for SQLite (note that since this is a prototype, SQLite data will be lost on deployments/restarts unless you mount a persistent disk, which is perfectly fine for this prototype phase).
