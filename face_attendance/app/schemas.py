from pydantic import BaseModel
from typing import Optional
from datetime import date, time
import json

# Student Schemas
class StudentBase(BaseModel):
    name: str
    reg_no: str
    department: str

class StudentCreate(StudentBase):
    face_image: str  # Base64 encoded image

class Student(StudentBase):
    id: int
    created_at: Optional[str] = None

    class Config:
        from_attributes = True

# Attendance Schemas
class AttendanceBase(BaseModel):
    student_id: int
    subject: str
    date: date
    time: time
    status: str = "Present"
    confidence_score: Optional[float] = None

class AttendanceCreate(AttendanceBase):
    pass

class Attendance(AttendanceBase):
    id: int
    created_at: Optional[str] = None

    class Config:
        from_attributes = True

# Request/Response Schemas
class RegisterStudentRequest(BaseModel):
    name: str
    reg_no: str
    department: str
    face_image: str  # Base64 encoded image

class MarkAttendanceRequest(BaseModel):
    face_image: str  # Base64 encoded image
    subject: str

class MarkAttendanceResponse(BaseModel):
    success: bool
    student_name: Optional[str] = None
    student_id: Optional[int] = None
    message: str
    confidence: Optional[float] = None

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class User(BaseModel):
    username: str
    email: Optional[str] = None
    disabled: Optional[bool] = None

class UserInDB(User):
    hashed_password: str

# Dashboard Schemas
class AttendanceStats(BaseModel):
    total_students: int
    today_present: int
    today_absent: int
    attendance_rate: float

class DailyAttendance(BaseModel):
    date: str
    present_count: int
    absent_count: int