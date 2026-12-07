# Task Management API

A RESTful Task Management API built with **FastAPI**, **PostgreSQL**, **Redis**, and **Supabase Auth**, containerized using Docker Compose.

The project demonstrates database abstraction through the Repository Pattern, containerized services, SQL query optimization, and secure API authentication using Supabase and JWTs.

## Features

### Task Management
- Create, retrieve, update, and delete tasks.
- Search tasks by title and filter by completion status.
- Combine search and filtering using query parameters.
- Retrieve task statistics using SQL aggregation.
- Track task creation and modification timestamps.
- Validate requests using Pydantic.

### Database & Infrastructure
- Manage database connections through FastAPI dependency injection.
- Use the Repository Pattern to abstract database operations.
- Automatically initialize the database schema.
- Use PostgreSQL as the persistent database.
- Integrate Redis and verify connectivity on application startup.
- Optimize title searches using a PostgreSQL index.
- Containerize the application and supporting services using Docker Compose.

### Authentication & Authorization
- Register users using Supabase Auth.
- Authenticate users with email and password.
- Generate and return access and refresh tokens.
- Verify JWT access tokens using Supabase.
- Protect API endpoints using reusable FastAPI dependencies.
- Retrieve authenticated user profile information.
- Implement logout using Supabase Admin Auth.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | REST API framework |
| PostgreSQL | Relational database |
| Redis | In-memory data store |
| Supabase Auth | User authentication and session management |
| Supabase Python SDK | Supabase integration |
| JWT | Access token authentication |
| Psycopg | PostgreSQL driver |
| Pydantic | Request validation |
| Docker & Docker Compose | Containerization and service orchestration |
| Uvicorn | ASGI server |

## Architecture

The application uses the **Repository Pattern** to separate database operations from business logic.

- The PostgreSQL repository implements the same interface as the previous repository.
- The service layer and API routes remain unchanged during the database migration.
- Database configuration is loaded from environment variables.
- Docker Compose manages the API, PostgreSQL, and Redis services.

Authentication is handled separately through Supabase:

- The Supabase public client handles signup, login, and user token verification.
- The Supabase admin client handles administrative authentication operations, including session revocation.
- A reusable FastAPI dependency (`get_current_user`) extracts and verifies access tokens before protected endpoints execute.

### Authentication Flow

1. The client sends email and password to the login endpoint.
2. Supabase authenticates the user and returns access and refresh tokens.
3. The client sends the access token in the `Authorization` header using the Bearer scheme.
4. The backend verifies the token with Supabase.
5. If valid, the protected endpoint receives the authenticated user's information.
6. If invalid or expired, the backend returns `401 Unauthorized`.

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/GhadaaEssam/task-management-api
cd task-management-api
```

### 2. Configure environment variables

Create a `.env` file based on `.env.example`:

```env
DATABASE_URL=postgresql://postgres:<password>@db:5432/task_manager
REDIS_URL=redis://redis:6379/0

SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_publishable_or_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_or_secret_key
```

Configure your Supabase project and obtain the required credentials from the Supabase Dashboard.

**Security notes:**
- Never commit `.env` to Git.
- Never expose the Supabase service-role or secret key to frontend applications.
- Use the public key for regular authentication operations and the admin client only for server-side administrative operations.

### 3. Start the application

Make sure Docker Desktop is running, then execute:

```bash
docker compose up --build
```

Docker Compose starts:
- FastAPI application
- PostgreSQL database
- Redis service

PostgreSQL data is stored in a Docker named volume to persist across container restarts.

### 4. Explore the API

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Task Management

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/tasks` | Retrieve all tasks |
| GET | `/tasks/{id}` | Retrieve a task by ID |
| POST | `/tasks` | Create a task |
| PATCH | `/tasks/{id}` | Partially update a task |
| DELETE | `/tasks/{id}` | Delete a task |
| GET | `/stats` | Retrieve task statistics |

### Authentication

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| POST | `/auth/signup` | Register a new user | Not required |
| POST | `/auth/login` | Authenticate and obtain tokens | Not required |
| POST | `/auth/logout` | Sign out and revoke the user's session | Required |

### Public & Protected Routes

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| GET | `/public/info` | Retrieve public information | Not required |
| GET | `/protected/profile` | Retrieve authenticated user profile | Required |
| GET | `/protected/dashboard` | Access the protected dashboard | Required |

## Authentication Usage

### Sign Up

Send a POST request to `/auth/signup`:

```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

On successful registration, the API returns `201 Created` with the user information.

### Log In

Send a POST request to `/auth/login`:

```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

On successful authentication, Supabase returns an access token and refresh token.

Example response:

```json
{
  "access_token": "<access_token>",
  "refresh_token": "<refresh_token>",
  "token_type": "bearer"
}
```

### Access Protected Endpoints

Include the access token in the HTTP Authorization header:

```http
Authorization: Bearer <access_token>
```

The backend validates the token using Supabase before allowing access.

- Valid token: `200 OK`
- Missing token: `401 Unauthorized`
- Invalid or expired token: `401 Unauthorized`

### Log Out

Send a POST request to `/auth/logout` with a valid Bearer access token.

The backend uses the Supabase Admin API to revoke the user's session.

Successful logout returns:

```http
204 No Content
```

**Note:** Revoking a Supabase session invalidates the session and prevents further token refresh. An already-issued access JWT may remain usable until its expiration, so protected endpoints continue to validate tokens with Supabase.

## Search and Filtering

`GET /tasks` supports optional query parameters:

| Parameter | Description |
|---|---|
| `search` | Search task titles using SQL `LIKE` |
| `done` | Filter by completion status |

Example:

```http
GET /tasks?search=milk&done=true
```

Tasks are returned in alphabetical order by title.

## Database Design

The PostgreSQL database contains a `tasks` table:

| Column | Type | Description |
|---|---|---|
| id | SERIAL / INTEGER | Primary key |
| title | TEXT | Task title |
| done | BOOLEAN | Completion status |
| created_at | TIMESTAMP | Creation timestamp |
| updated_at | TIMESTAMP | Last modification timestamp |

The database uses a persistent Docker volume named `task_manager_data`.

Database initialization is handled automatically, and the application uses environment-based configuration through `.env`.

## Redis Integration

Redis runs as a separate Docker Compose service.

The application connects to Redis using `REDIS_URL` and verifies connectivity using Redis `PING` during startup.

The Compose configuration includes a Redis health check to ensure the service is ready before the application starts.

## Database Indexing & Query Optimization

An index was added to the `tasks.title` column to optimize title-based lookups.

```sql
CREATE INDEX idx_tasks_title ON tasks(title);
ANALYZE tasks;
```

To evaluate its impact, `EXPLAIN ANALYZE` was executed before and after creating the index on a seeded table containing **100,003 records**.

**Query used:**

```sql
EXPLAIN ANALYZE
SELECT *
FROM tasks
WHERE title = 'Index demo task 050000';
```

### Before indexing

- Execution plan: Sequential Scan
- Execution time: 57.745 ms
- Rows removed by filter: 100,002

### After indexing

- Execution plan: Index Scan (`idx_tasks_title`)
- Execution time: 0.599 ms

The indexed query reduced execution time significantly by allowing PostgreSQL to locate matching records without scanning the entire table.

## Persistence Verification

PostgreSQL uses the Docker named volume `task_manager_data` to retain database records independently of the container lifecycle.

Persistence is tested by:

1. Creating tasks through the API.
2. Restarting the application and PostgreSQL container.
3. Retrieving the previously created tasks.
4. Confirming that the records remain available.

## Request Validation

Pydantic models validate incoming requests:

- Task titles cannot be empty or contain only whitespace.
- Partial updates validate only supplied fields.
- Empty PATCH requests are rejected.
- Explicit `null` values are rejected where actual values are required.
- Invalid requests are rejected before database operations.

Authentication request validation also checks that email and password fields are provided.

## Interactive API Documentation

FastAPI automatically generates interactive API documentation:

- [Swagger UI](http://localhost:8000/docs)
- [ReDoc](http://localhost:8000/redoc)

Swagger UI can be used to:
- Test task management endpoints.
- Register and authenticate users.
- Obtain access tokens.
- Authorize requests using Bearer tokens.
- Test public and protected endpoints.
- Test logout and authentication error responses.