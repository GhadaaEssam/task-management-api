from fastapi import APIRouter, Header, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends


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
    # 1. Missing header check:
    # In Swagger UI without clicking "Authorize", no Authorization header is sent,
    # so credentials is None and we return our custom 401 message.
    if not credentials:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"error": "Authorization header is missing."},
        )

    # 2. Scheme and token check:
    # HTTPBearer already splits "Bearer <token>" and puts the scheme (e.g. "Bearer")
    # in credentials.scheme and the raw token in credentials.credentials.
    # Comparing case-insensitively accepts "Bearer" or "bearer", and strip() catches
    # whitespace-only tokens.
    if credentials.scheme.lower() != "bearer" or not credentials.credentials.strip():
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"error": "Invalid authorization header format."},
        )

    # 3. Extract and use the token:
    # Clean any leading/trailing spaces; replace this with JWT decoding or DB token lookup.
    token = credentials.credentials.strip()
    return {"message": "access token recieved", "token": token}