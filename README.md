# mnemo

[![CI](https://github.com/LovRanRan/mnemo/actions/workflows/ci.yml/badge.svg)](https://github.com/LovRanRan/mnemo/actions/workflows/ci.yml)

`mnemo` is a production-style personal knowledge API for RAG-ready knowledge cards.
It provides authenticated CRUD endpoints, tenant-scoped tags, keyword search,
Redis-backed cache-aside reads, Redis fixed-window rate limiting, structured JSON
logs, Docker Compose local infrastructure, and CI quality gates.

## Status

- Project: Project 1, `personal-knowledge-api`
- State: Deployed on Railway
- GitHub: https://github.com/LovRanRan/mnemo
- Live API: https://mnemo-api-production-7754.up.railway.app
- Local docs: http://localhost:8000/docs

## Stack

| Layer | Technology |
| --- | --- |
| API | FastAPI, Pydantic v2, Uvicorn |
| Database | PostgreSQL, SQLAlchemy 2.0 async, asyncpg, Alembic |
| Auth | JWT access/refresh tokens, passlib argon2 |
| Cache and limits | Redis, cache-aside reads, fixed-window rate limiting |
| Observability | structlog JSON logs, request correlation IDs |
| Runtime | Docker, Docker Compose, Railway |
| Quality | uv, ruff, mypy strict, pytest, pytest-cov, GitHub Actions |

## Architecture

```mermaid
flowchart LR
    Client["Client / Swagger UI"] --> API["FastAPI app"]
    API --> Auth["JWT auth dependency"]
    API --> RateLimit["Redis rate-limit middleware"]
    API --> Cache["Redis cache-aside helpers"]
    API --> DB["PostgreSQL"]
    DB --> Alembic["Alembic migrations"]
    API --> Logs["structlog JSON logs + X-Request-ID"]
```

## Design Decisions

1. **Tenant scope is enforced in every protected query.** Cards and tags always
   filter by `current_user.id`, and cache keys include the user ID to prevent
   cross-user data leakage.
2. **List endpoints use cache-aside with explicit invalidation.** `GET /cards`
   and `GET /tags` read through Redis, then write JSON-safe Pydantic payloads on
   misses. Mutating endpoints delete per-user list-key prefixes with `SCAN`.
3. **Rate limiting is implemented as Redis fixed windows.** The middleware uses
   `INCR`, first-hit expiry, and `TTL`-derived `Retry-After` headers. It keeps
   the implementation inspectable while covering global and login-specific
   abuse paths.

## Endpoints

| Method | Path | Auth | Purpose |
| --- | --- | --- | --- |
| GET | `/health` | No | Liveness check |
| POST | `/auth/signup` | No | Create user account |
| POST | `/auth/login` | No | Return access and refresh tokens |
| POST | `/auth/refresh` | No | Exchange refresh token for a new token pair |
| GET | `/auth/me` | Yes | Return current user |
| POST | `/tags` | Yes | Create a tenant-scoped tag |
| GET | `/tags` | Yes | List tags with pagination and Redis cache |
| DELETE | `/tags/{tag_id}` | Yes | Delete a tag owned by the current user |
| POST | `/cards` | Yes | Create a knowledge card with optional tags |
| GET | `/cards` | Yes | List cards with pagination and Redis cache |
| GET | `/cards/search` | Yes | Keyword search over title and body |
| GET | `/cards/by-tag/{tag_id}` | Yes | List cards attached to a tag |
| GET | `/cards/{card_id}` | Yes | Read one card |
| PATCH | `/cards/{card_id}` | Yes | Update card fields or tag assignments |
| DELETE | `/cards/{card_id}` | Yes | Delete one card |

## Auth Flow

```bash
curl -X POST http://localhost:8000/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@example.com","password":"change-me-123"}'

curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@example.com","password":"change-me-123"}'

curl http://localhost:8000/auth/me \
  -H "Authorization: Bearer <access_token>"
```

## Local Dev

Create a local environment file:

```bash
cp .env.example .env
```

Run the full local stack:

```bash
docker compose up -d postgres redis
docker compose run --rm app alembic upgrade head
docker compose up -d app
curl http://localhost:8000/health
```

For direct Python development:

```bash
uv sync --extra dev
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

## Tests And Coverage

```bash
uv run ruff check app tests
uv run mypy --strict app tests
uv run pytest --cov=app --cov-report=term-missing --cov-fail-under=70
```

Current local coverage from Commit 7: **92.76%**.

## CI

GitHub Actions runs on `push` to `main` and on every pull request. The workflow
starts PostgreSQL and Redis service containers, runs Alembic migrations, then
executes ruff, strict mypy, and pytest with the 70% coverage floor.

## Deploy

Railway deployment uses the committed `Dockerfile` and `railway.json`.

Required Railway variables:

| Variable | Notes |
| --- | --- |
| `DATABASE_URL` | Railway Postgres URL, using the `postgresql+asyncpg://` scheme |
| `REDIS_URL` | Railway Redis URL |
| `JWT_SECRET` | Strong random secret |
| `JWT_ALGORITHM` | Defaults to `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Defaults to `15` |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Defaults to `7` |
| `CACHE_TTL_SECONDS` | Defaults to `60` |
| `GLOBAL_RATE_LIMIT_REQUESTS` | Defaults to `100` |
| `GLOBAL_RATE_LIMIT_WINDOW_SECONDS` | Defaults to `60` |
| `LOGIN_RATE_LIMIT_REQUESTS` | Defaults to `5` |
| `LOGIN_RATE_LIMIT_WINDOW_SECONDS` | Defaults to `60` |

Deploy flow:

```bash
railway login
railway init --name mnemo
railway add --database postgres
railway add --database redis
railway up
```

`railway.json` runs `alembic upgrade head` before deployment and uses `/health`
as the healthcheck. The Docker image starts Uvicorn on Railway's injected
`$PORT`, falling back to `8000` locally.

## Acceptance Checklist

| Criterion | Status |
| --- | --- |
| FastAPI app with at least 10 endpoints | Done |
| PostgreSQL via SQLAlchemy 2.0 async and Alembic migrations | Done |
| JWT auth with access and refresh tokens plus argon2 password hashing | Done |
| Redis caching on at least 2 endpoints plus rate limiting | Done |
| Docker Compose with app, PostgreSQL, and Redis | Done |
| GitHub Actions running pytest, ruff, and mypy on PR/push | Done |
| Test coverage at least 70% | Done, 92.76% local |
| Deployed to Railway and publicly accessible | Done |
| Structured logging with correlation IDs | Done |
| OpenAPI docs at `/docs` | Done |
| README with architecture diagram and 3 design decisions | Done |

## Lessons Learned

- SQLAlchemy async makes hidden lazy-loading explicit, which helped catch
  relationship-loading problems before they became production N+1 behavior.
- Cache payloads should cross the Redis boundary as JSON-safe dicts, then be
  validated back into response models on cache hits.
- Docker Compose service names matter: app containers connect to `postgres` and
  `redis`, not `localhost`.
- CI should run against real infrastructure boundaries when the app depends on
  PostgreSQL, Redis, and migrations.

## License

MIT License. See [LICENSE](LICENSE).

<!--
Interview talking points:
- I built this as the sync API foundation for a later event pipeline and RAG stack.
- The code keeps tenant isolation at the query and cache-key layers.
- The deployment path uses the same Docker image locally and on Railway.
-->
