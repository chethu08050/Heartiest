from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import date

from app.database import get_db
from app.models import Attendance, Student
from app.schemas import MarkAttendanceRequest, MarkAttendanceResponse, Attendance as AttendanceSchema
from app.services.attendance_service import AttendanceService
from app.security import get_current_user

router = APIRouter()

@router.post("/mark", response_model=MarkAttendanceResponse)
async def mark_attendance(request: MarkAttendanceRequest, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    """
    Mark attendance for a student based on face recognition
    """
    attendance_service = AttendanceService()
    
    result = attendance_service.mark_attendance(db, request.face_image, request.subject)
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])
    
    return result

@router.get("/student/{student_id}", response_model=List[AttendanceSchema])
async def get_attendance_by_student(student_id: int, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    """
    Get attendance records for a specific student
    """
    attendance_service = AttendanceService()
    attendance_records = attendance_service.get_attendance_by_student(db, student_id)
    
    if not attendance_records:
        raise HTTPException(status_code=404, detail="No attendance records found for this student")
    
    return attendance_records

@router.get("/subject/{subject}", response_model=List[AttendanceSchema])
async def get_attendance_by_subject(subject: str, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    """
    Get attendance records for a specific subject
    """
    attendance_service = AttendanceService()
    attendance_records = attendance_service.get_attendance_by_subject(db, subject)
    
    if not attendance_records:
        raise HTTPException(status_code=404, detail="No attendance records found for this subject")
    
    return attendance_records

@router.get("/date/{target_date}", response_model=List[AttendanceSchema])
async def get_attendance_by_date(target_date: date, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    """
    Get attendance records for a specific date
    """
    attendance_service = AttendanceService()
    attendance_records = attendance_service.get_attendance_by_date(db, target_date)
    
    if not attendance_records:
        raise HTTPException(status_code=404, detail="No attendance records found for this date")
    
    return attendance_records

@router.get("/recent")
async def get_recent_attendance(limit: int = 50, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    """
    Get recent attendance records
    """
    recent_attendance = db.query(Attendance).order_by(Attendance.created_at.desc()).limit(limit).all()
    
    if not recent_attendance:
        raise HTTPException(status_code=404, detail="No recent attendance records found")
    
    return recent_attendance