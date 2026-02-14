from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Student
from app.schemas import Student, StudentCreate, RegisterStudentRequest
from app.services.student_service import StudentService
from app.security import get_current_user

router = APIRouter()

@router.post("/", response_model=Student)
async def create_student(student_data: RegisterStudentRequest, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    """
    Register a new student with face encoding
    """
    student_service = StudentService()
    
    # Validate the face image
    is_valid, message = student_service.validate_face_image(student_data.face_image)
    if not is_valid:
        raise HTTPException(status_code=400, detail=message)
    
    # Check if student with this registration number already exists
    existing_student = student_service.get_student_by_reg_no(db, student_data.reg_no)
    if existing_student:
        raise HTTPException(status_code=400, detail="Student with this registration number already exists")
    
    # Prepare student data for creation
    student_create_data = StudentCreate(
        name=student_data.name,
        reg_no=student_data.reg_no,
        department=student_data.department
    )
    
    try:
        created_student = student_service.create_student(db, student_create_data, student_data.face_image)
        return created_student
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{student_id}", response_model=Student)
async def get_student(student_id: int, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    """
    Get a student by ID
    """
    student_service = StudentService()
    student = student_service.get_student_by_id(db, student_id)
    
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    return student

@router.get("/", response_model=List[Student])
async def get_all_students(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    """
    Get all students
    """
    student_service = StudentService()
    students = student_service.get_all_students(db)
    return students

@router.delete("/{student_id}")
async def delete_student(student_id: int, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    """
    Delete a student by ID
    """
    student_service = StudentService()
    success = student_service.delete_student(db, student_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Student not found")
    
    return {"message": "Student deleted successfully"}