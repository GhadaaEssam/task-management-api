from fastapi import APIRouter, HTTPException, status, Depends, Response
from fastapi.responses import JSONResponse
from app.dependencies.auth import get_current_user
from app.schemas.auth import AuthRequest
from app.database.supabase import supabase, supabase_admin

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/signup",status_code=status.HTTP_201_CREATED)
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
            detail={"error": "An error occurred during signup."}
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
    except Exception:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"error": "Invalid email or password."}
        )

@router.post("/logout")
def logout(auth: dict = Depends(get_current_user)):
    token = auth["token"]

    try:
        supabase_admin.auth.admin.sign_out(token)
    except Exception:
        raise HTTPException(
            status_code= 500,
            detail={"error": "An error occurred during logout."}
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)