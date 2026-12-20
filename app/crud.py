"""All database queries in one place."""
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Assignment, Role, Task, User
from app.schemas import AssignmentStatus, RoleName, TaskCreate, UserCreate
from app.security import hash_password


# ---------- Roles & users ----------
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


def _active_candidates():
    return (
        select(User)
        .join(Role, User.role_id == Role.id)
        .where(Role.name == RoleName.CANDIDATE.value, User.is_active.is_(True))
    )


def list_candidates(db: Session) -> list[User]:
    return list(db.scalars(_active_candidates().order_by(User.full_name)).unique())


def get_candidates_by_ids(db: Session, candidate_ids: set[int]) -> list[User]:
    query = _active_candidates().where(User.id.in_(candidate_ids))
    return list(db.scalars(query).unique())


# ---------- Tasks & assignments ----------
def create_task(db: Session, data: TaskCreate, hr_id: int, candidates: list[User]) -> list[Assignment]:
    """Create one task and assign it to every selected candidate."""
    task = Task(
        title=data.title,
        description=data.description,
        deadline=data.deadline,
        created_by=hr_id,
    )
    db.add(task)
    db.flush()  # gives the task an id before we create assignments

    assignments = [Assignment(task_id=task.id, candidate_id=c.id) for c in candidates]
    db.add_all(assignments)
    db.commit()
    for assignment in assignments:
        db.refresh(assignment)
    return assignments


def get_assignment(db: Session, assignment_id: int) -> Assignment | None:
    return db.get(Assignment, assignment_id)


def list_assignments(
    db: Session, candidate_id: int | None = None, status: AssignmentStatus | None = None
) -> list[Assignment]:
    """HR calls this without candidate_id (sees all); a candidate passes their own id."""
    query = select(Assignment).order_by(Assignment.id.desc())
    if candidate_id is not None:
        query = query.where(Assignment.candidate_id == candidate_id)
    if status is not None:
        query = query.where(Assignment.status == status.value)
    return list(db.scalars(query).unique())


def submit_assignment(db: Session, assignment: Assignment, link: str, note: str | None) -> Assignment:
    assignment.submission_link = link
    assignment.submission_note = note
    assignment.submitted_at = datetime.now()
    assignment.status = AssignmentStatus.SUBMITTED.value
    assignment.review_comment = None  # clear the old review when resubmitting
    assignment.reviewed_at = None
    db.commit()
    db.refresh(assignment)
    return assignment


def review_assignment(db: Session, assignment: Assignment, status: str, comment: str) -> Assignment:
    assignment.status = status
    assignment.review_comment = comment
    assignment.reviewed_at = datetime.now()
    db.commit()
    db.refresh(assignment)
    return assignment


def delete_assignment(db: Session, assignment: Assignment) -> None:
    """Delete one assignment. If it was the task's last assignment, delete the task too."""
    task_id = assignment.task_id
    db.delete(assignment)
    db.flush()

    still_assigned = db.scalar(select(Assignment.id).where(Assignment.task_id == task_id).limit(1))
    if still_assigned is None:
        db.delete(db.get(Task, task_id))
    db.commit()
