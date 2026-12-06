from fastapi import APIRouter, HTTPException, status
from app.schemas.auth import AuthRequest
from app.database.supabase import supabase

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/signup")
def signup(credentials: AuthRequest):

    if not credentials.email or not credentials.password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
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
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": str(e)}
        )