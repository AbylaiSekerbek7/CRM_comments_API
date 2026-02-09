# CRM Comments API (Test Task)

REST API module “Task Comments” for a CRM system.

Stack:
- Python 3.11
- FastAPI (Swagger / OpenAPI)
- PostgreSQL
- Async SQLAlchemy + asyncpg
- Alembic (migrations)
- JWT Auth (access + refresh)
- Docker Compose (PostgreSQL + API)

Swagger:
- http://localhost:8000/docs

---

## Features (What is implemented)

### 1) Auth + Users
- Minimal registration + authentication with JWT.
- Access token + Refresh token.

Endpoints:
- POST /api/v1/users — register user
- GET /api/v1/users/{id} — get user by id
- GET /api/v1/users — list users
- PATCH /api/v1/users/{id} — update user
- DELETE /api/v1/users/{id} — delete user
- POST /api/v1/auth/login — login (returns access + refresh)
- POST /api/v1/auth/refresh — refresh access token

User roles:
- user
- author

Password hashing:
- PBKDF2-SHA256 (stable inside Docker, no bcrypt issues)

### 2) Tasks
- CRUD for tasks
- Sorted by created_at DESC (newest first)

Endpoints:
- POST /api/v1/tasks — create task
- GET /api/v1/tasks/{id} — get task by id
- GET /api/v1/tasks — list tasks (newest first)
- PATCH /api/v1/tasks/{id} — update task
- DELETE /api/v1/tasks/{id} — delete task

Business rule:
- Only role=user can create a task.
- task.user_id is taken from JWT (not from request body).

### 3) Comments
- CRUD for comments
- Sorted by created_at DESC (newest first)
- Task 1—N Comments relationship is implemented (comment belongs to exactly one task)

Endpoints:
- POST /api/v1/comments — create comment
- GET /api/v1/comments?task_id=... — list comments for a task (newest first)
- GET /api/v1/comments/{id} — get comment by id
- PATCH /api/v1/comments/{id} — update comment
- DELETE /api/v1/comments/{id} — delete comment

Business rules:
- Only role=author can create a comment.
- Only the owner of a comment can edit/delete it (ownership check by user_id from JWT).
- comment.text is required (1–1000 chars).

---

## Database Design (Why this schema)

Core relations:
- User 1 — N Tasks (tasks.user_id)
- Task 1 — N Comments (comments.task_id)
- User 1 — N Comments (comments.user_id)

Note about the original statement:
The provided “Users has task_id” field is not normalized and would incorrectly force “one user → one task”.
For correct CRM logic and business rules, the relation is implemented as Tasks.user_id (one user can create many tasks).

---

## Run with Docker (Recommended)

### Requirements
- Docker Desktop installed and running

### Start
From project root (where docker-compose.yml is located):
1) Build & run:
   docker compose up -d --build

2) Check status:
   docker compose ps -a

3) Open Swagger:
   http://localhost:8000/docs

PostgreSQL is exposed to host machine on:
- localhost:5433

---

## Run locally (Optional)

1) Start only DB:
   docker compose up -d db

2) Create venv & install deps:
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt

3) Set DATABASE_URL for local run in .env:
   DATABASE_URL=postgresql+asyncpg://postgres:postgres@127.0.0.1:5433/crm_comments

4) Run migrations:
   alembic upgrade head

5) Run API:
   uvicorn app.main:app --reload

Swagger:
- http://127.0.0.1:8000/docs

---

## Quick API Test Flow (Swagger)

1) Register user (role=user)
   POST /api/v1/users

2) Register author (role=author)
   POST /api/v1/users

3) Login as user
   POST /api/v1/auth/login
   Copy access_token → Swagger "Authorize" → Bearer <token>

4) Create task as user
   POST /api/v1/tasks

5) Login as author and authorize
   POST /api/v1/auth/login

6) Create comment as author for the task
   POST /api/v1/comments

7) Check sorting:
   GET /api/v1/tasks
   GET /api/v1/comments?task_id=...

8) Ownership check:
   Another author cannot PATCH/DELETE чужой comment (403)

---

## Environment Variables

Main variables in `.env`:
- JWT_SECRET_KEY
- ACCESS_TOKEN_EXPIRE_MINUTES
- REFRESH_TOKEN_EXPIRE_DAYS
- DATABASE_URL

DATABASE_URL for Docker compose (api inside docker):
- postgresql+asyncpg://postgres:postgres@db:5432/crm_comments

DATABASE_URL for local run (host machine):
- postgresql+asyncpg://postgres:postgres@127.0.0.1:5433/crm_comments

---

## Project Structure

app/
  main.py                 - FastAPI app
  api/v1/                 - routers
  core/                   - settings, security (JWT, hashing)
  db/                     - SQLAlchemy engine/session/base
  models/                 - SQLAlchemy models (User/Task/Comment)
  schemas/                - Pydantic DTOs (validation)
  crud/                   - DB operations
alembic/                  - migrations

---

## Notes / Decisions

- Password hashing uses PBKDF2-SHA256 for stable Docker behavior.
- RBAC is implemented via role in JWT and dependencies in endpoints.
- Sorting is done on DB query level (ORDER BY created_at DESC).
- Ownership is checked by comparing comment.user_id with current_user.id.
