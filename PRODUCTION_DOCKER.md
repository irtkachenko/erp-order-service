# Production Docker

Production runs from `docker-compose.prod.yml`.

## Build and start

```bash
docker compose -f docker-compose.prod.yml up -d --build
```

The production stack:

- builds backend with the `production` Dockerfile target
- runs `alembic upgrade head` before starting the API
- builds frontend with the Next.js standalone output
- runs both app containers as non-root users
- adds healthchecks and restart policies
- keeps PostgreSQL internal to the Compose network

## Public URLs

By default:

- frontend: `http://localhost:3000`
- backend API: `http://localhost:8000`

Override ports and API URL with environment variables:

```bash
FRONTEND_EXTERNAL_PORT=3000
BACKEND_EXTERNAL_PORT=8000
NEXT_PUBLIC_API_URL=http://localhost:8000
```

`NEXT_PUBLIC_API_URL` is a build-time value for Next.js, so rebuild the frontend image after changing it.
