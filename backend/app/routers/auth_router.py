from fastapi import APIRouter, HTTPException, Depends, Header
from typing import Optional
from app.models.user import UserRegister, UserLogin, UserResponse, TokenResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

async def get_current_user(authorization: Optional[str] = Header(None)) -> Optional[UserResponse]:
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.split(" ")[1]
    payload = AuthService.decode_token(token)
    if not payload or "sub" not in payload:
        return None
    return await AuthService.get_user_by_id(payload["sub"])

@router.post("/register", response_model=TokenResponse)
async def register(user_data: UserRegister):
    try:
        user = await AuthService.register_user(user_data)
        token = AuthService.create_access_token(user.id, user.email)
        return TokenResponse(access_token=token, user=user)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")

@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    user = await AuthService.authenticate_user(credentials.email, credentials.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    token = AuthService.create_access_token(user.id, user.email)
    return TokenResponse(access_token=token, user=user)

@router.post("/demo", response_model=TokenResponse)
async def demo_login():
    """Quick 1-click login for legal counsel demonstration."""
    demo_email = "counsel.demo@lexirisk.com"
    user = await AuthService.authenticate_user(demo_email, "DemoPassword123!")
    if not user:
        # Create demo account if not exists
        user = await AuthService.register_user(UserRegister(
            username="alex_counsel",
            email=demo_email,
            password="DemoPassword123!",
            full_name="Alex Vance, Esq.",
            role="Senior Legal Counsel"
        ))
    token = AuthService.create_access_token(user.id, user.email)
    return TokenResponse(access_token=token, user=user)

@router.get("/me", response_model=UserResponse)
async def get_me(user: Optional[UserResponse] = Depends(get_current_user)):
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated or token expired.")
    return user

