from typing import Optional

from fastapi import Depends, HTTPException, Request, status

from app.repo.db import get_db
from app.repo.user_repo import get_user_by_id


def get_current_user(
    request: Request,
    conn=Depends(get_db),
):
    user_id: Optional[int] = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_303_SEE_OTHER, headers={"Location": "/login"})
    user = get_user_by_id(conn, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_303_SEE_OTHER, headers={"Location": "/login"})
    return user

