from pydantic import BaseModel, field_validator, model_validator
from typing import List, Optional
from models import Role, EnrollmentStatus
from datetime import datetime

class UserSchema(BaseModel):
    username: str
    email: str
    password: str
    confirm: str
    
    @model_validator(mode='before')
    def check_password(cls, values):
        if values.get('password') != values.get('confirm'):
            raise ValueError('Password is not same ')
        return values

class UserLoginSchema(BaseModel):
    username: str
    password: str

class TokenSchema(BaseModel):
    access_token: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: Role

    class Config:
        from_attributes = True

class CourseCreateSchema(BaseModel):
    title: str
    description: Optional[str] = None
    teacher_id: int

class CourseResponseSchema(BaseModel):
    id: int
    title: str
    is_active: bool
    teacher: UserResponse

    class Config:
        from_attributes = True

class EnrollStudentsSchema(BaseModel):
    student_ids: List[int]

class GradeCreateSchema(BaseModel):
    week_number: int
    day_number: int
    points: int
    
    @field_validator('points')
    def validate_points(cls, value, values):
        day = values.data.get('day_number')
        if day in range(1, 6) and not (1 <= value <= 6):
            raise ValueError('Points for day 1-5 must be between 1 and 6')
        if day == 6 and not (0 <= value <= 70):
            raise ValueError('Points for day 6 must be between 0 and 70')
        return value

class GradeResponseSchema(BaseModel):
    id: int
    week_number: int
    day_number: int
    points: int
    class Config:
        from_attributes = True

class CommentCreateSchema(BaseModel):
    text: str

class CommentResponseSchema(BaseModel):
    id: int
    text: str
    author_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class ProgressResponseSchema(BaseModel):
    weekly_totals: dict[int, int]
    overall_average: float
    final_status: str