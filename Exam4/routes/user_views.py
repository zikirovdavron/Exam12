# routes/user_views.py (полная обновленная версия)

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from db_config import get_db
from models import UserModel, Role, EnrollmentModel, GradeModel, CommentModel, CourseModel
from schemas import (
    UserResponse, GradeCreateSchema, GradeResponseSchema, 
    CommentCreateSchema, CommentResponseSchema, CourseResponseSchema, ProgressResponseSchema
)
from dependencies import get_current_user

user_router = APIRouter(tags=["Users & Progress"])

@user_router.get("/users/me", response_model=UserResponse)
async def get_my_profile(current_user: UserModel = Depends(get_current_user)):
    return current_user

@user_router.get("/students/me/courses", response_model=List[CourseResponseSchema])
def get_my_courses_as_student(current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role!=Role.student:
        raise HTTPException(status_code=403, detail="This endpoint is for students only")
    enrollments = db.query(EnrollmentModel).filter(EnrollmentModel.student_id == current_user.id).all()
    courses = [enrollment.course for enrollment in enrollments if enrollment.course.is_active]
    return courses

@user_router.get("/students/{student_id}/grades", response_model=List[GradeResponseSchema])
def get_student_grades(
    student_id: int, course_id: int,
    current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)
):
    if current_user.role == Role.student and current_user.id != student_id:
        raise HTTPException(status_code=403, detail="You can only view your own grades")

    enrollment = db.query(EnrollmentModel).filter_by(student_id=student_id, course_id=course_id).first()
    if not enrollment:
        raise HTTPException(status_code=404, detail="Student is not enrolled in this course")

    return enrollment.grades

@user_router.get("/students/{student_id}/progress", response_model=ProgressResponseSchema)
def get_student_progress(
    student_id: int, course_id: int,
    current_user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)
):
    if current_user.role == Role.student and current_user.id != student_id:
        raise HTTPException(status_code=403, detail="You can only view your own progress")

    enrollment = db.query(EnrollmentModel).filter_by(student_id=student_id, course_id=course_id).first()
    if not enrollment:
        raise HTTPException(status_code=404, detail="Student not found in this course")
    grades = enrollment.grades
    weekly_totals = {1: 0, 2: 0, 3: 0, 4: 0}
    for grade in grades:
        if grade.week_number in weekly_totals:
            weekly_totals[grade.week_number] += grade.points
    weeks_with_grades = [total for total in weekly_totals.values() if total > 0]
    overall_average = sum(weeks_with_grades) / len(weeks_with_grades) if weeks_with_grades else 0.0
    final_status ="In Progress"
    if enrollment.status!="active":
        final_status = enrollment.status.capitalize()

    return {
        "weekly_totals": weekly_totals,
        "overall_average": overall_average,
        "final_status": final_status
    }
@user_router.post("/courses/{course_id}/students/{student_id}/grades", response_model=GradeResponseSchema)
def set_grade_for_student(
    course_id: int, student_id: int, grade_data: GradeCreateSchema,
    teacher: UserModel = Depends(get_current_user), db: Session = Depends(get_db)
):
    if teacher.role!=Role.teacher:
         raise HTTPException(status_code=403, detail="Only teachers can set grades")
    course = db.query(CourseModel).filter(CourseModel.id == course_id, CourseModel.teacher_id==teacher.id).first()
    if not course:
        raise HTTPException(status_code=403, detail="You are not the teacher of this course or course does not exist")
    enrollment=db.query(EnrollmentModel).filter_by(course_id=course_id, student_id=student_id).first()
    if not enrollment:
        raise HTTPException(status_code=404, detail="Student is not enrolled in this course")
    existing_grade=db.query(GradeModel).filter_by(
        enrollment_id=enrollment.id, 
        week_number=grade_data.week_number, 
        day_number=grade_data.day_number
    ).first()
    if existing_grade:
        existing_grade.points=grade_data.points
        db.commit()
        db.refresh(existing_grade)
        return existing_grade
    else:
        new_grade = GradeModel(
            enrollment_id=enrollment.id,
            week_number=grade_data.week_number,
            day_number=grade_data.day_number,
            points=grade_data.points,
            created_by_id=teacher.id
        )
        db.add(new_grade)
        db.commit()
        db.refresh(new_grade)
        return new_grade