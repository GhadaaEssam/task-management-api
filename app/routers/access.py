from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from supabase_auth.errors import AuthApiError, AuthInvalidJwtError
from app.database.supabase import supabase
from fastapi import Depends
import logging
logger = logging.getLogger(__name__)


bearer_scheme = HTTPBearer(auto_error=False)
router = APIRouter(tags=["access"])

@router.get("/public/info",status_code=status.HTTP_200_OK)
def get_public_info():
    return {"message": "Welcome stranger! This info is public."}

@router.get("/protected/profile", status_code=status.HTTP_200_OK)
def get_protected_profile(
    # Depends(bearer_scheme) tells FastAPI to look for an "Authorization: Bearer <token>" header
    # and parse it into an HTTPAuthorizationCredentials object (scheme + credentials).
    # Because auto_error=False, FastAPI passes None instead of raising an automatic error
    # when the header is missing or malformed—letting our custom checks run first.
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
):
    if not credentials or not credentials.credentials.strip():
        return JSONResponse(status_code=401, content={"error": "Access token required"})

    token = credentials.credentials.strip()
    try:
        # Use the Supabase client to verify the access token
        response = supabase.auth.get_user(token)
        user = response.user
    except (AuthInvalidJwtError, AuthApiError):
        return JSONResponse(status_code=401, content={"error": "Invalid or expired token"})

    if not user:
        return JSONResponse(
                    status_code =401,
                    content = {
                        "error" : "Invalid or Expired Token"
                    }
                )

    return{
        "id": user.id,
        "email":user.email,
        "created_at":user.created_at
    }