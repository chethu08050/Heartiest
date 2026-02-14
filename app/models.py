from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, Date, Time
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    reg_no = Column(String(50), unique=True, nullable=False, index=True)
    department = Column(String(100), nullable=False)
    face_encoding = Column(String(2000), nullable=False)  # JSON string of face embedding
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship with attendance records
    attendances = relationship("Attendance", back_populates="student")


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"))
    subject = Column(String(100), nullable=False)
    date = Column(Date, nullable=False)
    time = Column(Time, nullable=False)
    status = Column(String(20), default="Present")
    confidence_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship with student
    student = relationship("Student", back_populates="attendances")