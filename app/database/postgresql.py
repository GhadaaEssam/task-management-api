import os
import psycopg
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

def get_db_connection():
    """
    Get a connection to the PostgreSQL database using the DATABASE_URL environment variable.
    Returns:
        conn: psycopg.Connection - The connection object to the PostgreSQL database.
    Raises:
        ValueError: If the DATABASE_URL environment variable is not set.
    """
    
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL environment variable is not set.")

    return psycopg.connect(DATABASE_URL) 

def initialize_database():
    schema_path = Path(__file__).with_name("schema.sql")        # find schema file in the same directory as this file

    with get_db_connection() as conn:
        conn.execute(schema_path.read_text(encoding="UTF-8"))
