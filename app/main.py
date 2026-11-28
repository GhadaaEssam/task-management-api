from fastapi import FastAPI, HTTPException, status, Response, Depends
from pydantic import BaseModel, Field, field_validator
from contextlib import asynccontextmanager
from typing import Optional
from app.database.sqlite import (
    get_statistics,
    initialize_database,
    get_task_by_id,
    insert_task,
    alter_task,
    remove_task,
    get_db_connection,
    get_filtered_tasks,
    get_statistics
)

# run command: python -m fastapi dev main.py

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize the database and create the tasks table if it doesn't exist
    initialize_database()
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def root():
    return { 
        "name": "Task API", 
        "version": "1.0", 
        "endpoints": ["/tasks"] 
    }

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.get("/stats")
def get_stats(db= Depends(get_db_connection)):
    con, cur = db
    return get_statistics(cur)

