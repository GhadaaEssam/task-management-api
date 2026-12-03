# app/database/factory.py
import os
from functools import lru_cache
from dotenv import load_dotenv
from app.database.postgresql import PostgreSQLTaskRepository
from app.database.sqlite import SQLiteTaskRepository

load_dotenv()

@lru_cache 
def get_task_repository():
    """
    Factory function to get the appropriate TaskRepository implementation based on the DB_TYPE environment variable.
    @lru_cache is used to cache the result of this function, so that the repository is only instantiated once per application run.
    """
    database_url = os.getenv("DATABASE_URL")
    if database_url.startswith(("postgresql://", "postgres://")):
        return PostgreSQLTaskRepository()
    else:
        return SQLiteTaskRepository()