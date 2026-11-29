from fastapi import APIRouter, HTTPException, status, Response, Depends
from pydantic import BaseModel, Field, field_validator
from app.database.factory import get_task_repository
from typing import Optional

router = APIRouter(prefix="/tasks", tags=["tasks"])

class TaskCreate(BaseModel):
    title: str = Field(min_length=1)

    # validator to ensure title is not empty or whitespace using field_validator decorator
    @field_validator('title')
    @classmethod
    def validate_title(cls, v):
        v = v.strip()  
        if not v:
            raise ValueError('Title must not be empty')
        return v
    
class TaskUpdate(BaseModel):
    title: Optional[str] = None
    done: Optional[bool] = None

    # validator to ensure title is not empty or whitespace using field_validator decorator
    # validators only run when the fields are provided. If a field is omitted, its default None is not rejected
    @field_validator('title')
    @classmethod
    def validate_title(cls, v):
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError('Title must not be empty')
        return v

    @field_validator("done")
    @classmethod
    def validate_done(cls, v):
        if v is None: 
            raise ValueError("Done cannot be null")
        return v

@router.get("/")
async def get_tasks(title: Optional[str] = None, done: Optional[bool] = None, repo=Depends(get_task_repository)):
    return repo.get_filtered_tasks(title=title, done=done)

@router.get("/{task_id}")
async def get_task(task_id: int, repo=Depends(get_task_repository)):
    task = repo.get_task_by_id(task_id)
    if task is None:
        raise HTTPException(
            status_code=404,
            detail={"error": f"Task {task_id} not found"}
        )
    return task 

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_task(new_task:TaskCreate, repo= Depends(get_task_repository)):
    task_id = repo.insert_task(title = new_task.title,done=False)
    return repo.get_task_by_id(task_id)

@router.patch("/{task_id}")
def update_task(task_id:int, updated_task:TaskUpdate,repo= Depends(get_task_repository)):
    if not updated_task.model_fields_set:
        raise HTTPException(status_code=400, detail={"error":"Request body must contain at least one of: title or done"})

    task = repo.alter_task(task_id,title= updated_task.title,done= updated_task.done)
    if task is None:
        raise HTTPException(status_code=404,detail= f"Task {task_id} not found")
    return task

@router.delete("/{task_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id:int, repo=Depends(get_task_repository)):
    if not repo.remove_task(task_id):
        raise HTTPException(status_code=404, detail={"error":f"Task {task_id} not found"})
    return Response(status_code=status.HTTP_204_NO_CONTENT)