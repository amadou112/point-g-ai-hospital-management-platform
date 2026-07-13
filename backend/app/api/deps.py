import uuid
from collections.abc import Callable

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import TokenType, decode_token
from app.db.session import get_db
from app.models.rbac import Role
from app.models.user import User


def _dev_bypass_user(db: Session) -> User:
    user = (
        db.query(User)
        .join(Role)
        .filter(Role.name == "system_administrator")
        .first()
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="DISABLE_AUTH is set but no system_administrator user exists — run the seed script",
        )
    return user


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    if settings.disable_auth:
        return _dev_bypass_user(db)

    token = request.cookies.get(settings.session_cookie_name)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    user_id = decode_token(token, TokenType.ACCESS)
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired session")

    user = db.get(User, uuid.UUID(user_id))
    if not user or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found or inactive")

    return user


def require_permissions(*required_codes: str) -> Callable[[User], User]:
    def dependency(user: User = Depends(get_current_user)) -> User:
        granted = {permission.code for permission in user.role.permissions}
        if not set(required_codes).issubset(granted):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action",
            )
        return user

    return dependency
