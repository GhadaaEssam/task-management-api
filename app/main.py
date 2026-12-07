import os
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database.factory import get_task_repository
from app.routers.tasks import router as tasks_router
from app.routers.stats import router as stats_router
from app.routers.auth import router as auth_router
from app.routers.access import router as access_router
from app.database.supabase import supabase
import redis.asyncio as redis

# run command: python -m fastapi dev main.py

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    initializes whichever database the factory selects when the app starts.
    """
    get_task_repository()

    # initialize Redis client
    redis_client = redis.from_url(
        os.getenv("REDIS_URL", 
                  "redis://localhost:6379"), 
                  decode_responses=True)

    # test the connection to Redis
    await redis_client.ping()
    print("Connected to Redis")

    # store the Redis client in the app state for later use
    app.state.redis = redis_client

    # test the connection to Supabase
    print("Server running and connected to Supabase")

    yield
    
    # close the Redis connection when the app shuts down
    await redis_client.close()

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def root():
    return { 
        "name": "Task API", 
        "version": "1.0", 
        "endpoints": ["/tasks","/stats","/auth","/health"] 
    }

@app.get("/health")
async def health_check():
    return {"status": "ok"}

app.include_router(tasks_router)
app.include_router(stats_router)
app.include_router(auth_router)
app.include_router(access_router)