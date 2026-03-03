# ML Inference Gateway

A production-style REST API that simulates an ML model serving platform. The focus is not on the models themselves — it's on the backend architecture: clean layering, JWT auth, model registry, prediction auditing, pagination, and a solid test suite.

---

## Features

- **JWT authentication** — token-based auth with configurable expiration
- **Model Registry** — register and list ML models with status lifecycle (`active`, `deprecated`, `archived`)
- **Prediction endpoint** — mock inference with sigmoid scoring, full input/output logging
- **Prediction audit** — every prediction is stored with user, latency, input and output
- **Pagination & filters** — consistent `limit/offset` pattern with a configurable max across all list endpoints
- **Structured errors** — machine-readable error codes (`MODEL_NOT_FOUND`, `UNAUTHORIZED`, etc.)
- **Structured logging** — timestamped logs with module context, no secrets ever logged
- **27 tests** — covering auth, models, predictions, edge cases and security

---

## Stack

| Layer     | Technology                                    |
| --------- | --------------------------------------------- |
| Framework | FastAPI                                       |
| ORM       | SQLModel (SQLAlchemy + Pydantic)              |
| Database  | SQLite (file-based, zero config)              |
| Auth      | JWT via `python-jose`, passwords via `bcrypt` |
| Config    | `pydantic-settings` (env vars + `.env` file)  |
| Tests     | `pytest` + `httpx` + in-memory SQLite         |
| Server    | Uvicorn                                       |

---

## Quickstart

```bash
# 1. Clone the repo
git clone https://github.com/your-username/ML-Inference-Gateway.git
cd ML-Inference-Gateway

# 2. Create and activate virtual environment
python -m venv .venv
# Windows
.\.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy env file and adjust if needed
cp .env.example .env

# 5. Run the API
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.  
Interactive docs: `http://127.0.0.1:8000/docs`

> In `dev` mode a default user `admin / admin` is created automatically on startup.

---

## Environment variables

| Variable         | Default                     | Description                                  |
| ---------------- | --------------------------- | -------------------------------------------- |
| `DATABASE_URL`   | `sqlite:///./ml_gateway.db` | SQLAlchemy connection string                 |
| `JWT_SECRET`     | `change-me-in-production`   | Secret key for signing JWT tokens            |
| `JWT_ALG`        | `HS256`                     | JWT signing algorithm                        |
| `JWT_EXPIRE_MIN` | `60`                        | Token lifetime in minutes                    |
| `MAX_LIMIT`      | `100`                       | Maximum allowed value for pagination `limit` |
| `ENV`            | `dev`                       | Runtime environment (`dev`, `test`, `prod`)  |

Copy `.env.example` to `.env` and set your own values. Never commit `.env`.

---

## API endpoints

### Auth

```
POST /api/v1/auth/token
```

Returns a JWT token. Body: `{ "username": "...", "password": "..." }`

### Model Registry

```
POST /api/v1/models          # Register a new model (auth required)
GET  /api/v1/models          # List models — ?status=active&limit=20&offset=0
```

### Predictions

```
POST /api/v1/predict/{model_name}    # Run a prediction (auth required)
GET  /api/v1/predictions             # List your prediction history — ?model_name=...&limit=20&offset=0
```

All list endpoints return:

```json
{
  "items": [...],
  "total": 42,
  "limit": 20,
  "offset": 0
}
```

All errors return:

```json
{
  "detail": {
    "code": "MODEL_NOT_FOUND",
    "message": "No active version found for model 'my-model'"
  }
}
```

Full interactive docs with request/response schemas available at `/docs`.

---

## Running tests

```bash
pytest tests/ -v
```

With coverage report:

```bash
pytest tests/ -v --cov=app --cov-report=term-missing
```

The test suite uses an in-memory SQLite database — no setup needed, no files created.

---

## Project structure

```
app/
├── main.py              # App entry point, lifespan, router registration
├── core/
│   ├── config.py        # Settings loaded from environment
│   ├── security.py      # Password hashing, JWT creation and decoding
│   ├── dependencies.py  # get_current_user — reusable auth dependency
│   ├── errors.py        # Centralised HTTP error helpers with error codes
│   └── logging.py       # Logging configuration
├── db/
│   ├── models.py        # SQLModel table definitions (User, MLModel, Prediction)
│   ├── session.py       # Engine and get_session dependency
│   └── init_db.py       # Table creation and dev seed on startup
├── schemas/
│   ├── common.py        # PaginatedResponse[T]
│   ├── auth.py          # TokenRequest, TokenResponse
│   ├── model.py         # ModelCreate, ModelRead
│   ├── predict.py       # PredictRequest, PredictResponse
│   └── prediction.py    # PredictionRead, PredictionsListResponse
├── services/
│   ├── model_service.py      # Model registry business logic
│   ├── predict_service.py    # Prediction execution, mock model, audit persistence
│   └── prediction_service.py # Prediction history with filters and pagination
└── routers/
    ├── auth.py          # POST /api/v1/auth/token
    ├── models.py        # POST/GET /api/v1/models
    ├── predict.py       # POST /api/v1/predict/{model_name}
    └── predictions.py   # GET /api/v1/predictions

tests/
├── conftest.py          # Fixtures: in-memory DB, test client, auth helpers
├── test_auth.py
├── test_models.py
├── test_predict.py
└── test_predictions.py
```

Each layer has a single responsibility:

- **Routers** handle HTTP: parse input, call service, return response.
- **Services** own business logic: validation, orchestration, DB writes.
- **DB** handles persistence: table definitions and session management.
- **Schemas** define contracts: what comes in and what goes out.

---

## Architecture decisions

**SQLModel over plain SQLAlchemy** — SQLModel combines SQLAlchemy models and Pydantic schemas in one class. For a project this size it significantly reduces boilerplate without giving up flexibility.

**Flat user model, no roles** — keeping auth simple on purpose. A `get_current_user` dependency is the single auth contract. Adding roles later would only require extending that one function.

**SQLite for persistence** — zero infrastructure overhead. The `DATABASE_URL` env var is the only thing that needs to change to switch to PostgreSQL in production.

**Mock model with sigmoid** — the inference logic is intentionally trivial. The interesting parts are around it: request tracing with UUIDs, latency measurement, input/output serialization, and audit persistence.

---

## Limitations and future improvements

- **Single user type** — no admin vs regular user distinction. Easy to add with a `role` field on `User`.
- **No migrations** — uses `create_all` on startup. For a real project, use [Alembic](https://alembic.sqlalchemy.org/).
- **Mock inference only** — replace `_mock_predict` in `predict_service.py` with any real model (sklearn, ONNX, API call, etc.).
- **No rate limiting** — straightforward to add with `slowapi` or a middleware.
- **SQLite in production** — fine for demos, use PostgreSQL for anything real.

---

## License

MIT
