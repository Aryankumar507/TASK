"""All database queries in one place."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Role, User
from app.schemas import RoleName, UserCreate
from app.security import hash_password


def create_default_roles(db: Session) -> None:
    for role_name in RoleName:
        exists = db.scalar(select(Role).where(Role.name == role_name.value))
        if not exists:
            db.add(Role(name=role_name.value))
    db.commit()


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email))


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


def create_user(db: Session, data: UserCreate, role_name: RoleName) -> User:
    role = db.scalar(select(Role).where(Role.name == role_name.value))
    user = User(
        full_name=data.full_name,
        email=data.email,
        password_hash=hash_password(data.password),
        role_id=role.id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
