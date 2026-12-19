"""Dependencies for protected routes."""
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.models import User
from app.schemas import RoleName
from app.security import read_token

bearer = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    error = HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token.")
    try:
        user_id = read_token(credentials.credentials)
    except (jwt.PyJWTError, ValueError):
        raise error

    user = crud.get_user_by_id(db, user_id)
    if user is None or not user.is_active:
        raise error
    return user


def _require_role(role: RoleName):
    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role.name != role.value:
            raise HTTPException(status.HTTP_403_FORBIDDEN, f"Only {role.value} can do this.")
        return user

    return checker


require_hr = _require_role(RoleName.HR)  # use on HR-only routes: Depends(require_hr)
require_candidate = _require_role(RoleName.CANDIDATE)
