from typing import Optional

import bcrypt

from app.domain.models import User
from app.repo import user_repo


class AuthService:
    def register(self, conn, email: str, password: str) -> Optional[User]:
        existing = user_repo.get_user_by_email(conn, email)
        if existing:
            return None
        return user_repo.create_user(conn, email, password)

    def authenticate(self, conn, email: str, password: str) -> Optional[User]:
        user = user_repo.get_user_by_email(conn, email)
        if not user:
            return None
        if not bcrypt.checkpw(password.encode("utf-8"), user.password_hash):
            return None
        return user

