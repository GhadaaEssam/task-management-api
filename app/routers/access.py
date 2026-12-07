from fastapi import APIRouter, status,Depends
from app.dependencies.auth import get_current_user
import logging
logger = logging.getLogger(__name__)

router = APIRouter(tags=["access"])

@router.get("/public/info",status_code=status.HTTP_200_OK)
def get_public_info():
    return {"message": "Welcome stranger! This info is public."}

@router.get("/protected/profile", status_code=status.HTTP_200_OK)
def get_protected_profile(auth: dict = Depends(get_current_user)):
    # removed token extraction and validation from the endpoint.
    # Depends(get_current_user) tells FastAPI to execute our dependency first.
    # If authentication fails, the endpoint never runs.
    # If authentication succeeds, we receive the user and token through auth.

    user = auth["user"]
    return{
        "id": user.id,
        "email":user.email,
        "created_at":user.created_at
    }

@router.get("/protected/dashboard", status_code=status.HTTP_200_OK)
def get_protected_dashboard(auth: dict = Depends(get_current_user)):
    user = auth["user"]
    return{ "Welcome to your dashboard!" }