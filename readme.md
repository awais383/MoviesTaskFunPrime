# Movie API — Mini Movie Scraper + REST API

Scrapes movie listings from MyDramaList into Postgres, then serves them through a JWT-protected FastAPI backend.

## Requirements

- Python 3.10+
- PostgreSQL running locally

## Testing the API

Open **http://127.0.0.1:8000/docs**, click **Authorize**, enter your `ADMIN_USERNAME` 'admin' and password 'admin123'— all protected endpoints will work automatically.

Or via Postman:
1. `POST /auth/login` with form-data `username` and `password`
2. Copy the returned `access_token`
3. Add header `Authorization: Bearer <token>` to protected requests

## Tech Stack

- **Scraper:** requests + BeautifulSoup
- **API:** FastAPI
- **DB / ORM:** PostgreSQL + SQLModel
- **Migrations:** Alembic
- **Auth:** JWT (python-jose) + bcrypt (passlib)
- **Dependency management:** uv (pyproject.toml)

## Setup (under 5 minutes)

### 1. Install dependencies
```bash
uv sync
```

### 2. Create your `.env`
Copy `.env.example` to `.env` and fill in real values:
```bash
cp .env.example .env
```

| Variable | Description |
|---|---|
| `DATABASE_URL` | Postgres connection string, e.g. `postgresql://postgres:yourpassword@localhost:5432/moviedb` |
| `JWT_SECRET_KEY` | Any long random string |
| `JWT_ALGORITHM` | `HS256` (default) |
| `JWT_EXPIRE_MINUTES` | Token lifetime in minutes (default `60`) |
| `ADMIN_USERNAME` | Username used to log into the API |
| `ADMIN_PASSWORD_HASH` | Bcrypt hash of your chosen admin password — generate it with: |

```bash
uv run python -c "from passlib.context import CryptContext; print(CryptContext(schemes=['bcrypt']).hash('yourpassword'))"
```

### 3. Create the database
```bash
psql -U postgres -c "CREATE DATABASE moviedb;"
```

### 4. Run migrations
```bash
uv run alembic upgrade head
```

### 5. Run the scraper
```bash
uv run scrape.py
```
Safe to re-run — duplicates are skipped via `source_url`.

### 6. Start the API
```bash
uv run uvicorn app.main:app --reload
```

Visit **http://127.0.0.1:8000/docs** for interactive Swagger UI.

## API Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/auth/login` | ❌ | Returns a JWT access token |
| GET | `/movies?page=&limit=` | ✅ | Paginated list of movies |
| GET | `/movies/{id}` | ✅ | Single movie detail |
| PATCH | `/movies/{id}` | ✅ | Update `title` and/or `genres` |
| DELETE | `/movies/{id}` | ✅ | Delete a movie |

Protected routes require an `Authorization: Bearer <token>` header.

## Notes

- `LIST_URL` in `scrape.py` targets `mydramalist.com/movies/popular` with `MAX_PAGES = 5`. Adjust as needed.
- No credentials are hardcoded anywhere — all secrets are loaded from `.env`.