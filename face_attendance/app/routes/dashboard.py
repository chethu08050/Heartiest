from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import os
from datetime import date, timedelta

from app.database import get_db
from app.schemas import AttendanceStats, DailyAttendance
from app.services.attendance_service import AttendanceService
from app.security import get_current_user

router = APIRouter()

@router.get("/stats", response_model=AttendanceStats)
async def get_attendance_stats(db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    """
    Get overall attendance statistics
    """
    attendance_service = AttendanceService()
    stats = attendance_service.get_attendance_statistics(db)
    
    return AttendanceStats(**stats)

@router.get("/daily-stats", response_model=List[DailyAttendance])
async def get_daily_attendance_stats(days: int = 7, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    """
    Get daily attendance statistics for the last N days
    """
    attendance_service = AttendanceService()
    daily_stats = attendance_service.get_daily_attendance_stats(db, days)
    
    return [DailyAttendance(**stat) for stat in daily_stats]

@router.post("/export")
async def export_attendance(start_date: date, end_date: date, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    """
    Export attendance data to CSV
    """
    # Create export directory if it doesn't exist
    export_dir = "uploads/exports"
    os.makedirs(export_dir, exist_ok=True)
    
    # Generate filename with timestamp
    filename = f"attendance_export_{start_date}_{end_date}_{current_user}.csv"
    filepath = os.path.join(export_dir, filename)
    
    attendance_service = AttendanceService()
    success = attendance_service.export_attendance_to_csv(db, filepath, start_date, end_date)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to export attendance data")
    
    # Return the path to the exported file
    return {"message": "Export successful", "filepath": filepath}

@router.get("/recent-activities")
async def get_recent_activities(limit: int = 10, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    """
    Get recent attendance activities
    """
    from app.models import Attendance, Student
    from sqlalchemy import desc
    
    # Join attendance with student to get student names
    recent_activities = db.query(Attendance, Student).join(Student).order_by(desc(Attendance.created_at)).limit(limit).all()
    
    activities = []
    for attendance, student in recent_activities:
        activities.append({
            "id": attendance.id,
            "student_name": student.name,
            "reg_no": student.reg_no,
            "subject": attendance.subject,
            "date": attendance.date,
            "time": attendance.time,
            "confidence_score": attendance.confidence_score,
            "created_at": attendance.created_at
        })
    
    return activities