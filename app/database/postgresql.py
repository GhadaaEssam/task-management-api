import os
import psycopg
from dotenv import load_dotenv
from pathlib import Path
from psycopg.rows import dict_row # used to get results as dictionaries instead of tuples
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
        """
        Internal method to establish a connection to the PostgreSQL database.
        It uses the DATABASE_URL environment variable to connect to the database.
        Returns:
            A connection object to the PostgreSQL database. 
        Raises:
            ValueError: If the DATABASE_URL environment variable is not set.
        """
        if not DATABASE_URL:
            raise ValueError("DATABASE_URL environment variable is not set.")
        return psycopg.connect(DATABASE_URL, row_factory=dict_row)

    def initialize_database(self):
        """
        Initializes the PostgreSQL database by creating the tasks table if it doesn't exist.
        It reads the SQL schema from the schema.sql file located in the same directory as this script.
    
        Raises:
            FileNotFoundError: If the schema.sql file is not found in the expected location.
        """
        schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
        with self._connect() as con:
            con.execute(schema)

    def insert_task(self, title, done=False):
        """
        Inserts a new task into the PostgreSQL database and returns the ID of the newly created task.
        """
        with self._connect() as con:
            # use parameterized query to prevent SQL injection instead of f-string formatting
            row = con.execute(
                "INSERT INTO tasks (title, done) VALUES (%s, %s) RETURNING id",
                (title, done),
            ).fetchone() # fetchone() retrieves one result row
            return row["id"]

    def get_all_tasks(self):
        """
        Retrieves all tasks from the PostgreSQL database.
        Returns:
            list: A list of dictionaries representing the tasks.
        """
        with self._connect() as con:
            rows = con.execute("SELECT * FROM tasks").fetchall() # fetchall() retrieves all result rows
            return [dict(row) for row in rows]

    def get_task_by_id(self, task_id):
        """
        Retrieves a task from the PostgreSQL database based on its ID.
        Args:
            task_id (int): The ID of the task to be retrieved.
        Returns:
            dict or None: A dictionary representing the task if found, None otherwise.
        """
        with self._connect() as con:
            row = con.execute(
                "SELECT * FROM tasks WHERE id=%s", (task_id,)
            ).fetchone()
            return dict(row) if row else None

    def alter_task(self, task_id, title=None, done=None):
        """
        Build query dynamically because PATCH requests Because PATCH requests should allow partial updates.
        """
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
            con.execute(
                f"UPDATE tasks SET {', '.join(updates)} WHERE id=%s", 
            params
        )
        return self.get_task_by_id(task_id)

    def remove_task(self, task_id):
        """
        Removes a task from the PostgreSQL database based on its ID.
        Args:
            task_id (int): The ID of the task to be removed.
        Returns:
            bool: True if the task was removed, False otherwise.
        """
        with self._connect() as con:
            cur = con.execute(
                "DELETE FROM tasks WHERE id=%s", (task_id,)
            )
            return cur.rowcount > 0

    def get_filtered_tasks(self, title=None, done=None):
        """
        Retrieves tasks from the PostgreSQL database based on optional filtering criteria.
        WHERE TRUE makes dynamically adding conditions easier
        ILIKE is used for case-insensitive pattern matching in PostgreSQL.

        Args:
            title (str, optional): A substring to filter tasks by title. Defaults to None.
            done (bool, optional): A boolean to filter tasks by completion status. Defaults to None.
        Returns:
            list[dict]: A list of dictionaries representing the filtered tasks. 
            
        """
        query = "SELECT * FROM tasks WHERE TRUE"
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
        """
        Retrieves statistics about tasks from the PostgreSQL database, including total tasks, completed tasks, pending tasks, and the percentage of completed tasks.
        * NULLIF is used to avoid division by zero when calculating the percentage of completed tasks.
        * COALESCE is used to return 0 if the result of the division is NULL (which can happen if there are no tasks).
        
        Returns:
            dict: A dictionary containing the statistics of tasks.
        """
        with self._connect() as con:
            row = con.execute("""
                SELECT COUNT(*) AS total,
                       COUNT(CASE WHEN done THEN 1 END) AS completed,
                       COUNT(CASE WHEN NOT done THEN 1 END) AS pending,
                       COALESCE(ROUND(
                       100.0 * COUNT(*) FILTER (WHERE done) / NULLIF(COUNT(*), 0), 2
                   ), 0) AS done_percentage
                FROM tasks
            """).fetchone()
            return {
                "total_tasks": row["total"],
                "completed_tasks": row["completed"],
                "pending_tasks": row["pending"],
                "done_percentage": float(row["done_percentage"])
            }