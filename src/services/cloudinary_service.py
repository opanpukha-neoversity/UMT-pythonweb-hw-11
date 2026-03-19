import cloudinary
import cloudinary.uploader
from fastapi import HTTPException, UploadFile, status

from src.conf.config import get_settings

settings = get_settings()


class CloudinaryService:
    def __init__(self) -> None:
        if settings.cloudinary_cloud_name and settings.cloudinary_api_key and settings.cloudinary_api_secret:
            cloudinary.config(
                cloud_name=settings.cloudinary_cloud_name,
                api_key=settings.cloudinary_api_key,
                api_secret=settings.cloudinary_api_secret,
                secure=True,
            )

    def upload_avatar(self, file: UploadFile, public_id: str) -> str:
        if not (settings.cloudinary_cloud_name and settings.cloudinary_api_key and settings.cloudinary_api_secret):
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Cloudinary is not configured. Fill CLOUDINARY_* variables in .env",
            )

        result = cloudinary.uploader.upload(
            file.file,
            folder="avatars",
            public_id=public_id,
            overwrite=True,
            resource_type="image",
        )
        return result["secure_url"]
