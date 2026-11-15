# Production Deployment Guide

## Local Deployment
1. Set up a PostgreSQL database and a Qdrant instance.
2. Provide configurations in `.env.example` to `.env` across `frontend/`, `backend/`, and root.
3. Start backend: `uvicorn app.main:app`
4. Start frontend: `npm run build && npm start`

## Docker Deployment

This project contains a fully configured `docker-compose.yml` file.

### Prerequisites
- Docker Engine
- Docker Compose

### 1. Environment Variables
Copy the root `.env.example` to `.env` and configure your credentials:
```bash
cp .env.example .env
```
Fill out `POSTGRES_PASSWORD`, `JWT_SECRET_KEY`, and `GROQ_API_KEY`.

### 2. Database Configuration
PostgreSQL is automatically provisioned via the `postgres` service with persistent volume `postgres_data`.

### 3. Qdrant Configuration
Qdrant is provisioned via the `qdrant` service with persistent volume `qdrant_data`. The internal Docker network resolves it via `http://qdrant:6333`.

### 4. Groq Configuration
Make sure your `GROQ_API_KEY` is present in your `.env` file before building.

### 5. Build Commands
```bash
docker compose build
```

### 6. Start Commands
```bash
docker compose up -d
```
The frontend will be available at port 3000, and backend on port 8000.

### 7. Migration Commands
To run the database migrations on the production backend container:
```bash
docker compose exec backend alembic upgrade head
```

### 8. Health Checks
The backend has internal health checks at `/api/v1/health`. Docker compose integrates these healthchecks natively to determine container readiness.

### 9. Production Troubleshooting
- **Logs:** Run `docker compose logs -f` to tail the logs of all services.
- **Database Issues:** Verify credentials in `.env` match between PostgreSQL and backend services.
- **Qdrant Timeout:** Ensure Qdrant completes initialization before sending heavy load.

### 10. Security Checklist
- [ ] No secrets committed into git repository.
- [ ] Secure cookies configured (`cookie_secure: true` in production).
- [ ] JWT tokens using strong minimum 32-character keys.
- [ ] CORS strictly limits endpoints (no `allow_origins=["*"]`).
