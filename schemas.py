from pydantic import BaseModel


class StudentResponse(BaseModel):
    id: int
    full_name: str
    email: str

    class Config:
        from_attributes = True


class CourseStudentResponse(BaseModel):
    course_id: int
    course_name: str
    total_students: int
    students: list[StudentResponse]