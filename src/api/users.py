from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from src.database.db import get_db
from src.repository.users import UserRepository
from src.schemas import UserResponse
from src.services.auth import get_current_user
from src.services.cloudinary_service import CloudinaryService
from src.services.rate_limiter import limit_me_requests

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
def read_users_me(current_user=Depends(limit_me_requests)):
    return current_user


@router.patch("/avatar", response_model=UserResponse)
def update_avatar(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    avatar_url = CloudinaryService().upload_avatar(file, public_id=f"user_{current_user.id}_avatar")
    user = UserRepository(db).update_avatar(current_user, avatar_url)
    return user
