# Deployment

Untested: the Docker files were written without Docker available. Expect to fix small things.

## Run with Docker Desktop (Windows 11)
1. Copy `.env.example` to `.env`, set `POSTGRES_PASSWORD` and `JWT_SECRET`.
2. `docker compose up --build` (the first build downloads several GB).
3. Open http://localhost:8080. With Ollama, run it on Windows; the containers reach it at host.docker.internal.

## Before putting it on the internet
- Use HTTPS. Put a reverse proxy with a certificate (Caddy, or your host's load balancer) in front of port 8080, and change CORS_ORIGINS in docker-compose.yml to your real address.
- Keep the Postgres and Qdrant ports unpublished (they are by default). Back up the `dbdata` and `qdrantdata` volumes.
- Run one backend container. Login limits are counted in memory, and indexing runs inside the backend process, so a restart mid-index leaves "generating embeddings" or "indexing" until you select Analyze again.
- A hosted AI provider receives pieces of users' code. Tell users.
- Tokens are kept in browser storage, so a cross-site scripting bug would expose them. Keep dependencies updated.
- Add a password reset and email checks before opening registration to the public.
