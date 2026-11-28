from fastapi import APIRouter, Depends
from app.database.factory import get_task_repository

router = APIRouter(prefix = "/stats", tags=["statistics"])

@router.get("")
def get_stats(repo= Depends(get_task_repository)):
    return repo.get_statistics()
