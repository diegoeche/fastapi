# FastAPI Hello World

A simple FastAPI application with database connectivity and health check endpoint.

## Setup

### Prerequisites

- Python 3.11+
- [uv](https://docs.astral.sh/uv/) package manager
- Docker with Docker Compose V2

### Installation

1. Install uv if you haven't already:
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. Install dependencies:
   ```bash
   uv sync
   ```

3. Set up environment variables:
   Create a `.env` file with your database configuration:
   ```bash
   DB_HOST=localhost
   DB_PORT=5435
   DB_USER=user
   DB_PASSWORD=password
   DB_NAME=app
   ```

4. Start the database service:
   ```bash
   docker compose up -d
   ```

### Running the Application

Start the development server:
```bash
uv run uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### Testing

Run all tests:
```bash
uv run pytest -v
```

Run a specific test:
```bash
uv run pytest test_hello.py::test_health -v
```

Tests automatically load environment variables from `.env.tests`.

### API Endpoints

- `GET /health` - Returns `{"status": "OK"}` if database connection is successful