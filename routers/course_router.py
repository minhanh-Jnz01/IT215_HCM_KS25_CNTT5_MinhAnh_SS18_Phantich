from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from schemas import CourseStudentResponse
from services import get_students_by_course

router = APIRouter(
    prefix="/courses",
    tags=["Courses"]
)


@router.get(
    "/{course_id}/students",
    response_model=CourseStudentResponse
)
def get_course_students(
    course_id: int,
    db: Session = Depends(get_db)
):
    return get_students_by_course(db, course_id)