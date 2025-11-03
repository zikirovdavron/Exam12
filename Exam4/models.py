from sqlalchemy.orm import DeclarativeBase, relationship
from sqlalchemy import Column, Integer, String, Enum, ForeignKey, DateTime, Boolean, Table, UniqueConstraint
from datetime import datetime
import enum

class BaseModel(DeclarativeBase):
    pass

class Role(str, enum.Enum):
    admin="Admin"
    teacher="Teacher"
    student="Student"

class EnrollmentStatus(str, enum.Enum):
    active="active"
    completed="completed"
    failed="failed"


class UserModel(BaseModel):
    __tablename__="users"
    id=Column(Integer, primary_key=True, index=True)
    username=Column(String, unique=True, nullable=False)
    email=Column(String, unique=True, nullable=False)
    password_hash=Column(String, nullable=False)
    role=Column(Enum(Role), nullable=False, default=Role.student)
    created_at=Column(DateTime, default=datetime.utcnow)
    is_active=Column(Boolean, default=True)
    enrollments=relationship("EnrollmentModel", back_populates="student")

class CourseModel(BaseModel):
    __tablename__="courses"
    id=Column(Integer, primary_key=True, index=True)
    title=Column(String, nullable=False)
    description=Column(String, nullable=True)
    start_date=Column(DateTime, default=datetime.utcnow)
    end_date=Column(DateTime, nullable=False)
    is_active=Column(Boolean, default=True)
    teacher_id=Column(Integer, ForeignKey("users.id")) 
    teacher=relationship("UserModel")
    enrollments=relationship("EnrollmentModel", back_populates="course")


class EnrollmentModel(BaseModel):
    __tablename__="enrollments"
    id=Column(Integer, primary_key=True, autoincrement=True)
    student_id=Column(Integer, ForeignKey("users.id"), nullable=False)
    course_id=Column(Integer, ForeignKey("courses.id"), nullable=False)
    status=Column(Enum(EnrollmentStatus), default=EnrollmentStatus.active)
    student=relationship("UserModel", back_populates="enrollments")
    course=relationship("CourseModel", back_populates="enrollments")
    grades=relationship("GradeModel", back_populates="enrollment")
    __table_args__=(UniqueConstraint('student_id', 'course_id', name='_student_course_uc'),)


class GradeModel(BaseModel):
    __tablename__="grades"
    id=Column(Integer, primary_key=True)
    enrollment_id=Column(Integer, ForeignKey("enrollments.id")) 
    week_number=Column(Integer, nullable=False)
    day_number=Column(Integer, nullable=False)
    points=Column(Integer, nullable=False)
    created_by_id=Column(Integer, ForeignKey("users.id"))
    created_at=Column(DateTime, default=datetime.utcnow)
    created_by=relationship("UserModel")
    enrollment=relationship("EnrollmentModel", back_populates="grades")

class CommentModel(BaseModel):
    __tablename__ = "comments"
    id=Column(Integer, primary_key=True)
    student_id=Column(Integer, ForeignKey("users.id"))
    author_id=Column(Integer, ForeignKey("users.id"))
    text=Column(String, nullable=False)
    created_at=Column(DateTime, default=datetime.utcnow)
    author=relationship("UserModel", foreign_keys=[author_id])

class Blacklist(BaseModel):
    __tablename__="blacklist"
    id=Column(Integer, primary_key=True)
    jwt=Column(String, unique=True, nullable=False)