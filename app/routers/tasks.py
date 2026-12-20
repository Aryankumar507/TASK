from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.deps import require_candidate, require_hr
from app.models import User
from app.schemas import (
    AssignmentResponse,
    AssignmentStatus,
    CandidateResponse,
    ReviewRequest,
    SubmitRequest,
    TaskCreate,
)

router = APIRouter(tags=["Tasks"])


# ---------------- HR ----------------
@router.get("/candidates", response_model=list[CandidateResponse])
def list_candidates(db: Session = Depends(get_db), _: User = Depends(require_hr)):
    """HR: all candidates, so tasks can be assigned to them."""
    return crud.list_candidates(db)


@router.post("/tasks", response_model=list[AssignmentResponse], status_code=status.HTTP_201_CREATED)
def create_task(data: TaskCreate, db: Session = Depends(get_db), hr: User = Depends(require_hr)):
    """HR: create a task and assign it to one or more candidates."""
    candidate_ids = set(data.candidate_ids)
    candidates = crud.get_candidates_by_ids(db, candidate_ids)
    if len(candidates) != len(candidate_ids):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "One or more selected candidates are invalid.")
    return crud.create_task(db, data, hr.id, candidates)


@router.get("/assignments", response_model=list[AssignmentResponse])
def list_all_assignments(
    status_filter: AssignmentStatus | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    _: User = Depends(require_hr),
):
    """HR: every assignment, optionally filtered by ?status=submitted."""
    return crud.list_assignments(db, status=status_filter)


@router.patch("/assignments/{assignment_id}/review", response_model=AssignmentResponse)
def review_assignment(
    assignment_id: int,
    data: ReviewRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_hr),
):
    """HR: mark submitted work as completed or rejected, with a written review."""
    assignment = crud.get_assignment(db, assignment_id)
    if assignment is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Assignment not found.")
    if assignment.status != AssignmentStatus.SUBMITTED.value:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Only submitted work can be reviewed.")
    return crud.review_assignment(db, assignment, data.status, data.comment)


@router.delete("/assignments/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_assignment(
    assignment_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_hr),
):
    """HR: delete an assigned task (works at any status)."""
    assignment = crud.get_assignment(db, assignment_id)
    if assignment is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Assignment not found.")
    crud.delete_assignment(db, assignment)


# ---------------- Candidate ----------------
@router.get("/my-assignments", response_model=list[AssignmentResponse])
def my_assignments(db: Session = Depends(get_db), candidate: User = Depends(require_candidate)):
    """Candidate: tasks assigned to me."""
    return crud.list_assignments(db, candidate_id=candidate.id)


@router.post("/assignments/{assignment_id}/submit", response_model=AssignmentResponse)
def submit_assignment(
    assignment_id: int,
    data: SubmitRequest,
    db: Session = Depends(get_db),
    candidate: User = Depends(require_candidate),
):
    """Candidate: submit the link of my finished work (also used to resubmit)."""
    assignment = crud.get_assignment(db, assignment_id)
    if assignment is None or assignment.candidate_id != candidate.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Task not found.")
    if assignment.status not in (AssignmentStatus.ASSIGNED.value, AssignmentStatus.REJECTED.value):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "This task cannot be submitted right now.")
    return crud.submit_assignment(db, assignment, str(data.link), data.note)
