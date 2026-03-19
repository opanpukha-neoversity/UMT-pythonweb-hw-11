from sqlalchemy import select
from sqlalchemy.orm import Session

from src.database.models import User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.scalar(select(User).where(User.id == user_id))

    def create(self, username: str, email: str, hashed_password: str, avatar_url: str | None = None) -> User:
        user = User(username=username, email=email, hashed_password=hashed_password, avatar_url=avatar_url)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def confirm_email(self, user: User) -> User:
        user.confirmed = True
        self.db.commit()
        self.db.refresh(user)
        return user

    def update_avatar(self, user: User, avatar_url: str) -> User:
        user.avatar_url = avatar_url
        self.db.commit()
        self.db.refresh(user)
        return user
