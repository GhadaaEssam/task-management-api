from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database.factory import get_task_repository
from app.routers.tasks import router as tasks_router
from app.routers.stats import router as stats_router

# run command: python -m fastapi dev main.py

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    initializes whichever database the factory selects when the app starts.
    """
    get_task_repository()
    yield

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def root():
    return { 
        "name": "Task API", 
        "version": "1.0", 
        "endpoints": ["/tasks","/stats"] 
    }

@app.get("/health")
async def health_check():
    return {"status": "ok"}

app.include_router(tasks_router)
app.include_router(stats_router)
