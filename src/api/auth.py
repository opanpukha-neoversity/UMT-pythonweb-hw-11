from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from src.database.db import get_db
from src.repository.users import UserRepository
from src.schemas import RequestEmail, Token, UserCreate, UserResponse
from src.services.auth import AuthService
from src.services.email import EmailService

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(body: UserCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    repository = UserRepository(db)
    existing_user = repository.get_by_email(body.email)
    if existing_user is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Account already exists")

    auth_service = AuthService()
    hashed_password = auth_service.get_password_hash(body.password)
    user = repository.create(username=body.username, email=body.email, hashed_password=hashed_password)
    background_tasks.add_task(EmailService().send_verification_email, user)
    return user


@router.post("/login", response_model=Token, status_code=status.HTTP_201_CREATED)
def login(body: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    repository = UserRepository(db)
    user = repository.get_by_email(body.username)
    auth_service = AuthService()

    if user is None or not auth_service.verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    access_token = auth_service.create_access_token(data={"sub": str(user.id)})
    return Token(access_token=access_token)


@router.get("/verify-email/{token}")
def verify_email(token: str, db: Session = Depends(get_db)):
    auth_service = AuthService()
    email = auth_service.get_email_from_token(token)

    repository = UserRepository(db)
    user = repository.get_by_email(email)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user.confirmed:
        return {"message": "Your email is already confirmed"}

    repository.confirm_email(user)
    return {"message": "Email successfully confirmed"}


@router.post("/request-email")
def request_email_verification(body: RequestEmail, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    repository = UserRepository(db)
    user = repository.get_by_email(body.email)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if user.confirmed:
        return {"message": "Your email is already confirmed"}

    background_tasks.add_task(EmailService().send_verification_email, user)
    return {"message": "Check your email for verification instructions"}
