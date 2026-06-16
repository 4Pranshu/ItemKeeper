from sqlmodel import Session, select

from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token
from app.exceptions import UnauthorizedError, DuplicateError
from app.models import user
from app.models.user import User, UserRegister, UserResponse, UserLogin, Token
from app.core.security import verify_token


# ── Register ──────────────────────────────────
def register_user(user_data: UserRegister, session: Session) -> UserResponse:
    existing_email = session.exec(select(User).where(User.email == user_data.email)).first()
    if existing_email:
        raise DuplicateError("Email already registered")

    existing_username = session.exec(select(User).where(User.username == user_data.username)).first()
    if existing_username:
        raise DuplicateError("Username already registered")

    hashed_password = hash_password(user_data.password)
    new_user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hashed_password,
    )

    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    return UserResponse.model_validate(new_user)


# ── Login ──────────────────────────────────
def login_user(user_data: UserLogin, session: Session) -> Token:
    user: User = session.exec(select(User).where(User.email == user_data.email)).first()
    if not user:
        raise UnauthorizedError("Email doesn't exist")

    is_correct_pass = verify_password(user_data.password, user.hashed_password)
    if not is_correct_pass:
        raise UnauthorizedError("Incorrect email or password")

    is_user_active = user.is_active
    if not is_user_active:
        raise UnauthorizedError("User is not active")

    access_token = create_access_token(data={"sub": user_data.email})
    refresh_token = create_refresh_token(data={"sub": user_data.email})
    return Token(access_token=access_token, refresh_token=refresh_token)


# ── For Refreshing Access Token ──────────────────────────────────
def refresh_access_token(refresh_token: str, session: Session) -> Token:
    email = verify_token(refresh_token, token_type="refresh")
    if not email:
        raise UnauthorizedError("Invalid refresh token")

    user: User = session.exec(select(User).where(User.email == email)).first()
    if not user:
        raise UnauthorizedError("Email doesn't exist")
    if not user.is_active:
        raise UnauthorizedError("User is not active")

    new_access_token = create_access_token(data={"sub": user.email})
    new_refresh_token = create_refresh_token(data={"sub": user.email})

    return Token(access_token=new_access_token, refresh_token=new_refresh_token)
