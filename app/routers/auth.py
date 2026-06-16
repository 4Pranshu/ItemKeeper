from fastapi import APIRouter, status, Depends
from sqlmodel import Session

from app.database import get_session
from app.models.user import UserRegister, UserLogin, Token, UserResponse
from app.services import auth_service

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(user_data: UserRegister, session: Session = Depends(get_session)):
    return auth_service.register_user(user_data, session)


@router.post("/login", response_model=Token, status_code=status.HTTP_200_OK)
async def login_user(user_data: UserLogin, session: Session = Depends(get_session)):
    return auth_service.login_user(user_data, session)


@router.post("/refresh", response_model=Token, status_code=status.HTTP_200_OK)
async def refresh_token(token_data: Token, session: Session = Depends(get_session)):
    return auth_service.refresh_access_token(token_data.refresh_token, session)
