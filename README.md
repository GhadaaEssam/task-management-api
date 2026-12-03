# Task Management API

A RESTful Task Management API built with **FastAPI**, **PostgreSQL**, and **Redis**, containerized using Docker Compose.

The project demonstrates database abstraction through the Repository Pattern, containerized services, persistent database storage, and SQL query optimization.

## Features

- Create, retrieve, update, and delete tasks.
- Search tasks by title and filter by completion status.
- Combine search and filtering using query parameters.
- Retrieve task statistics using SQL aggregation.
- Track task creation and modification timestamps.
- Validate requests using Pydantic.
- Manage database connections through FastAPI dependency injection.
- Automatically initialize the database schema.
- Use PostgreSQL as the persistent database.
- Integrate Redis and verify connectivity on application startup.
- Optimize title searches using a PostgreSQL index.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | REST API framework |
| PostgreSQL | Relational database |
| Redis | In-memory data store |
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

This allows the database implementation to change without modifying the application logic.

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
```

The `.env` file contains local credentials and is excluded from Git.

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

### Search and Filtering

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

<text-placeholder></text-placeholder>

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

## Interactive API Documentation

FastAPI automatically generates interactive documentation:

- [Swagger UI](http://localhost:8000/docs)
- [ReDoc](http://localhost:8000/redoc)

These interfaces allow you to explore and test the API endpoints directly.