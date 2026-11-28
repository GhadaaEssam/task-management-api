import os
import psycopg
from dotenv import load_dotenv
from pathlib import Path
from psycopg.rows import dict_row
from app.database.repository import TaskRepository

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

class PostgreSQLTaskRepository(TaskRepository):
    """
    A task repository implementation using PostgreSQL.
    Few important notes:
        1. PostgreSQL uses %s as a placeholder for parameters in SQL queries, unlike SQLite which uses ?.
        2. The ILIKE operator is used for case-insensitive pattern matching in PostgreSQL
        3. The RETURNING clause is used in PostgreSQL to return values from the inserted row, which is not available in SQLite.
        4. The psycopg library is used to connect to PostgreSQL, and it supports context managers for connection handling.
        5. The class implements the same repository methods as SQLite
    """
    def _connect(self):
        if not DATABASE_URL:
            raise ValueError("DATABASE_URL environment variable is not set.")
        return psycopg.connect(DATABASE_URL, row_factory=dict_row)

    def initialize_database(self):
        schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
        with self._connect() as con:
            con.execute(schema)

    def insert_task(self, title, done=False):
        with self._connect() as con:
            row = con.execute(
                "INSERT INTO tasks (title, done) VALUES (%s, %s) RETURNING id",
                (title, done),
            ).fetchone()
            return row["id"]

    def get_all_tasks(self):
        with self._connect() as con:
            rows = con.execute("SELECT * FROM tasks").fetchall()
            return rows 

    def get_task_by_id(self, task_id):
        with self._connect() as con:
            row = con.execute("SELECT * FROM tasks WHERE id=%s", (task_id,)).fetchone()
            return dict(row) if row else None

    def alter_task(self, task_id, title=None, done=None):
        updates, params = [], []
        if title is not None:
            updates.append("title=%s")
            params.append(title)
        if done is not None:
            updates.append("done=%s")
            params.append(done)
        if not updates:
            return self.get_task_by_id(task_id)
        updates.append("updated_at=CURRENT_TIMESTAMP")
        params.append(task_id)
        with self._connect() as con:
            con.execute(f"UPDATE tasks SET {', '.join(updates)} WHERE id=%s", params)
        return self.get_task_by_id(task_id)

    def remove_task(self, task_id):
        with self._connect() as con:
            cur = con.execute("DELETE FROM tasks WHERE id=%s", (task_id,))
            return cur.rowcount > 0

    def get_filtered_tasks(self, title=None, done=None):
        query = "SELECT * FROM tasks WHERE 1=1"
        params = []
        if title is not None:
            query += " AND title ILIKE %s"
            params.append(f"%{title}%")
        if done is not None:
            query += " AND done=%s"
            params.append(done)
        query += " ORDER BY title ASC"
        with self._connect() as con:
            return[dict(row) for row in con.execute(query, params).fetchall()]

    def get_statistics(self):
        with self._connect() as con:
            row = con.execute("""
                SELECT COUNT(*) AS total,
                       COUNT(CASE WHEN done THEN 1 END) AS completed,
                       COUNT(CASE WHEN NOT done THEN 1 END) AS pending,
                       ROUND(
                           CASE WHEN COUNT(*) = 0 THEN 0
                           ELSE (COUNT(CASE WHEN done THEN 1 END)::decimal / COUNT(*)) * 100
                           END, 2
                       ) AS done_percentage
                FROM tasks
            """).fetchone()
            return {
                "total_tasks": row["total"],
                "completed_tasks": row["completed"],
                "pending_tasks": row["pending"],
                "done_percentage": float(row["done_percentage"])
            }
        