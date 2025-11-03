from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List
from db_config import get_db
from models import CourseModel, UserModel, Role, EnrollmentModel
from schemas import CourseCreateSchema, CourseResponseSchema, EnrollStudentsSchema
from dependencies import is_admin

course_router=APIRouter(prefix="/courses", tags=["Courses"])

@course_router.post("", response_model=CourseResponseSchema, dependencies=[Depends(is_admin)])
def create_course(course_data: CourseCreateSchema, db: Session = Depends(get_db)):
    teacher=db.query(UserModel).filter(UserModel.id==course_data.teacher_id, UserModel.role==Role.teacher).first()
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")

    new_course=CourseModel(
        title=course_data.title,
        description=course_data.description,
        teacher_id=course_data.teacher_id,
        end_date=datetime.utcnow() + timedelta(weeks=4)
    )
    db.add(new_course)
    db.commit()
    db.refresh(new_course)
    return new_course

@course_router.get("", response_model=List[CourseResponseSchema])
def get_active_courses(db: Session=Depends(get_db)):
    courses=db.query(CourseModel).filter(CourseModel.is_active==True).all()
    return courses

@course_router.post("/{course_id}/enroll", status_code=status.HTTP_201_CREATED, dependencies=[Depends(is_admin)])
def enroll_students_to_course(course_id: int, data: EnrollStudentsSchema, db: Session=Depends(get_db)):
    course=db.query(CourseModel).filter(CourseModel.id==course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    for student_id in data.student_ids:
        student=db.query(UserModel).filter(UserModel.id==student_id, UserModel.role==Role.student).first()
        if student:
            existing_enrollment=db.query(EnrollmentModel).filter_by(student_id=student_id, course_id=course_id).first()
            if not existing_enrollment:
                enrollment=EnrollmentModel(student_id=student_id, course_id=course_id)
                db.add(enrollment)
    
    db.commit()
    return {"message": "Students enrolled successfully"}

@course_router.delete("/{course_id}/deactivate", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(is_admin)])
def deactivate_course(course_id: int, db: Session = Depends(get_db)):
    course=db.query(CourseModel).filter(CourseModel.id==course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    course.is_active=False
    db.commit()
    return {"message": "Course deactivated"}