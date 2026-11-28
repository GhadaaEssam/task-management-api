import sqlite3
from pathlib import Path
from app.database.repository import TaskRepository
from contextlib import contextmanager

DB_PATH = Path(__file__).resolve().parents[2] / "tasks.db"

class SQLiteTaskRepository(TaskRepository):
    """
    A task repository implementation using SQLite.
    """
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def initialize_database(self):
        with self._connection() as con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    done BOOLEAN NOT NULL DEFAULT FALSE CHECK(done IN (0, 1)),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
            columns = {row[1] for row in con.execute("PRAGMA table_info(tasks)")}
            if "created_at" not in columns:
                con.execute("ALTER TABLE tasks ADD COLUMN created_at TEXT")
            if "updated_at" not in columns:
                con.execute("ALTER TABLE tasks ADD COLUMN updated_at TEXT")
            con.execute("UPDATE tasks SET created_at=CURRENT_TIMESTAMP WHERE created_at IS NULL")
            con.execute("UPDATE tasks SET updated_at=CURRENT_TIMESTAMP WHERE updated_at IS NULL")

    @staticmethod
    def _dict(row):
        return dict(row) if row else None

    def _connect(self):
        con = self.get_connection()
        con.row_factory = sqlite3.Row
        return con

    @contextmanager
    def _connection(self):
        con = self._connect()
        try:
            yield con
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def insert_task(self, title, done=False):
        with self._connection() as con:
            cur = con.execute("""
                INSERT INTO tasks(title, done) VALUES (?, ?)
            """, (title, done))
            return cur.lastrowid

    def get_all_tasks(self):
        with self._connection() as con:
            return [dict(row) for row in con.execute("SELECT * FROM tasks")]

    def get_task_by_id(self, task_id):
        with self._connection() as con:
            row = con.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
            return self._dict(row)

    def alter_task(self, task_id, title=None, done=None):
        updates, params = [], []
        if title is not None:
            updates.append("title=?")
            params.append(title)
        if done is not None:
            updates.append("done=?")
            params.append(done)
        if not updates:
            return self.get_task_by_id(task_id)
        updates.append("updated_at=CURRENT_TIMESTAMP")
        params.append(task_id)
        with self._connection() as con:
            con.execute(f"UPDATE tasks SET {', '.join(updates)} WHERE id=?", params)
        return self.get_task_by_id(task_id)

    def remove_task(self, task_id):
        with self._connection() as con:
            cur = con.execute("DELETE FROM tasks WHERE id=?", (task_id,))
            return cur.rowcount > 0

    def get_filtered_tasks(self, title=None, done=None):
        query, params = "SELECT * FROM tasks WHERE 1=1", []
        if title is not None:
            query += " AND title LIKE ?"
            params.append(f"%{title}%")
        if done is not None:
            query += " AND done=?"
            params.append(done)
        query += " ORDER BY title ASC"
        with self._connection() as con:
            return [dict(row) for row in con.execute(query, params)]

    def get_statistics(self):
        with self._connection() as con:
            row = con.execute("""
                SELECT COUNT(*) AS total,
                       COUNT(CASE WHEN done=1 THEN 1 END) AS completed,
                       COUNT(CASE WHEN done=0 THEN 1 END) AS pending,
                       COALESCE(ROUND(100.0 * SUM(done) / NULLIF(COUNT(*), 0), 2), 0)
                           AS done_percentage
                FROM tasks
            """).fetchone()
            return {
                "total_tasks": row["total"],
                "completed_tasks": row["completed"],
                "pending_tasks": row["pending"],
                "done_percentage": row["done_percentage"]
            }