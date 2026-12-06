from fastapi import APIRouter, HTTPException, status
from app.schemas.auth import AuthRequest
from app.database.supabase import supabase

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/signup")
def signup(credentials: AuthRequest):

    if not credentials.email or not credentials.password:
        raise HTTPException(
            status_code= 400,
            detail={"error": "Email and password are required."}
        )
    
    try:
        response = supabase.auth.sign_up({
            "email": credentials.email,
            "password": credentials.password
        })
        return {
            "user": response.user, 
            "message": "User signed up successfully."
        }
    except Exception as e:
        raise HTTPException(
            status_code= 500,
            detail={"error": str(e)}
        )

@router.post("/login")
def login(credentials: AuthRequest):
    if not credentials.email or not credentials.password:
        raise HTTPException(
            status_code= 400,
            detail={"error": "Email and password are required."}
        )
    try:
        response = supabase.auth.sign_in_with_password({
            "email": credentials.email,
            "password": credentials.password
        })
        return {
            "access_token": response.session.access_token,
            "refresh_token": response.session.refresh_token,
            "token_type": "bearer",
        }
    except Exception as e:
        raise HTTPException(
            status_code= 401,
            detail= {"error": "Invalid login credentials"}
        )