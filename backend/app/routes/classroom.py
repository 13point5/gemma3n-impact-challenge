from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from ..database import get_session
from ..models import (
    Classroom,
    ClassroomCreate,
    ClassroomRead,
    ClassroomUpdate,
)

router = APIRouter()


@router.post("/classrooms/", response_model=ClassroomRead)
def create_classroom(
    classroom: ClassroomCreate, session: Session = Depends(get_session)
):
    """Create a new classroom"""
    db_classroom = Classroom.model_validate(classroom)
    session.add(db_classroom)
    session.commit()
    session.refresh(db_classroom)
    return db_classroom


@router.get("/classrooms/", response_model=List[ClassroomRead])
def read_classrooms(session: Session = Depends(get_session)):
    """Get all classrooms"""
    classrooms = session.exec(select(Classroom)).all()
    return classrooms


@router.get("/classrooms/{classroom_id}", response_model=ClassroomRead)
def read_classroom(classroom_id: int, session: Session = Depends(get_session)):
    """Get a classroom by ID"""
    classroom = session.get(Classroom, classroom_id)
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")
    return classroom


@router.put("/classrooms/{classroom_id}", response_model=ClassroomRead)
def update_classroom(
    classroom_id: int,
    classroom_update: ClassroomUpdate,
    session: Session = Depends(get_session),
):
    """Update a classroom by ID"""
    classroom = session.get(Classroom, classroom_id)
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")

    update_data = classroom_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(classroom, field, value)

    session.add(classroom)
    session.commit()
    session.refresh(classroom)
    return classroom


@router.delete("/classrooms/{classroom_id}")
def delete_classroom(
    classroom_id: int, session: Session = Depends(get_session)
):
    """Delete a classroom by ID"""
    classroom = session.get(Classroom, classroom_id)
    if not classroom:
        raise HTTPException(status_code=404, detail="Classroom not found")
    session.delete(classroom)
    session.commit()
    return {"message": "Classroom deleted successfully"}
