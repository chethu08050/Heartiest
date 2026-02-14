from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, datetime, time
from sqlalchemy import func, and_

from app.models import Attendance, Student
from app.schemas import AttendanceCreate, Attendance
from app.face_recognition.face_matcher import FaceMatcher
from app.face_recognition.face_encoder import FaceEncoder
from app.face_recognition.liveness_detector import SimpleLivenessDetector

class AttendanceService:
    def __init__(self):
        self.face_matcher = FaceMatcher()
        self.face_encoder = FaceEncoder()
        self.liveness_detector = SimpleLivenessDetector()
    
    def mark_attendance(self, db: Session, face_image: str, subject: str) -> dict:
        """
        Mark attendance for a student based on face recognition
        Args:
            db: Database session
            face_image: Base64 encoded face image
            subject: Subject for which attendance is being marked
        Returns:
            Dictionary with attendance marking result
        """
        # First, check if the face is live (anti-spoofing)
        try:
            image_array = self.face_encoder.base64_to_array(face_image)
            is_live = self.liveness_detector.detect_liveness(image_array)
            
            if not is_live:
                return {
                    "success": False,
                    "message": "Face not detected as live. Anti-spoofing check failed.",
                    "student_name": None,
                    "student_id": None,
                    "confidence": 0.0
                }
        except Exception:
            # If liveness detection fails, we'll continue with face recognition
            # This prevents the system from failing completely if liveness detection has issues
            pass
        
        # Encode the face from the image
        query_encoding = self.face_encoder.encode_face_from_base64(face_image)
        
        if query_encoding is None:
            return {
                "success": False,
                "message": "No face detected in the image. Please ensure your face is clearly visible.",
                "student_name": None,
                "student_id": None,
                "confidence": 0.0
            }
        
        # Load known faces from database for matching
        known_faces_data = self.get_known_faces_from_db(db)
        self.face_matcher.load_known_faces(known_faces_data)
        
        # Find the best matching student
        matched_student_id, confidence = self.face_matcher.find_best_match(query_encoding)
        
        if matched_student_id is None:
            return {
                "success": False,
                "message": "Face not recognized. Please register first or ensure your face is clearly visible.",
                "student_name": None,
                "student_id": None,
                "confidence": 0.0
            }
        
        # Get student details
        student = db.query(Student).filter(Student.id == matched_student_id).first()
        if not student:
            return {
                "success": False,
                "message": "Student record not found in database.",
                "student_name": None,
                "student_id": None,
                "confidence": 0.0
            }
        
        # Check if attendance is already marked for today for this student and subject
        today = date.today()
        existing_attendance = db.query(Attendance).filter(
            and_(
                Attendance.student_id == matched_student_id,
                Attendance.subject == subject,
                Attendance.date == today
            )
        ).first()
        
        if existing_attendance:
            return {
                "success": True,
                "message": f"Attendance already marked for {student.name} today for {subject}",
                "student_name": student.name,
                "student_id": student.id,
                "confidence": confidence
            }
        
        # Create new attendance record
        attendance_record = Attendance(
            student_id=matched_student_id,
            subject=subject,
            date=today,
            time=datetime.now().time(),
            confidence_score=confidence
        )
        
        db.add(attendance_record)
        db.commit()
        db.refresh(attendance_record)
        
        return {
            "success": True,
            "message": f"Attendance marked successfully for {student.name}",
            "student_name": student.name,
            "student_id": student.id,
            "confidence": confidence
        }
    
    def get_known_faces_from_db(self, db: Session) -> List[tuple]:
        """
        Get all face encodings and corresponding student IDs from database
        Args:
            db: Database session
        Returns:
            List of tuples containing (deserialized_encoding, student_id)
        """
        from app.services.student_service import StudentService
        student_service = StudentService()
        return student_service.get_face_encodings_for_matching(db)
    
    def get_attendance_by_date(self, db: Session, target_date: date) -> List[Attendance]:
        """
        Get all attendance records for a specific date
        Args:
            db: Database session
            target_date: Date for which to retrieve attendance
        Returns:
            List of Attendance objects
        """
        return db.query(Attendance).filter(Attendance.date == target_date).all()
    
    def get_attendance_by_student(self, db: Session, student_id: int) -> List[Attendance]:
        """
        Get all attendance records for a specific student
        Args:
            db: Database session
            student_id: ID of the student
        Returns:
            List of Attendance objects
        """
        return db.query(Attendance).filter(Attendance.student_id == student_id).all()
    
    def get_attendance_by_subject(self, db: Session, subject: str) -> List[Attendance]:
        """
        Get all attendance records for a specific subject
        Args:
            db: Database session
            subject: Subject for which to retrieve attendance
        Returns:
            List of Attendance objects
        """
        return db.query(Attendance).filter(Attendance.subject == subject).all()
    
    def get_attendance_statistics(self, db: Session) -> dict:
        """
        Get overall attendance statistics
        Args:
            db: Database session
        Returns:
            Dictionary containing attendance statistics
        """
        total_students = db.query(Student).count()
        
        today = date.today()
        today_attendance = db.query(Attendance).filter(Attendance.date == today).all()
        
        # Count present and absent students for today
        present_count = len(today_attendance)
        
        # Get all registered students
        all_students = db.query(Student).all()
        absent_count = len(all_students) - present_count
        
        # Calculate attendance rate
        attendance_rate = (present_count / total_students * 100) if total_students > 0 else 0
        
        return {
            "total_students": total_students,
            "today_present": present_count,
            "today_absent": absent_count,
            "attendance_rate": round(attendance_rate, 2)
        }
    
    def get_daily_attendance_stats(self, db: Session, days: int = 7) -> List[dict]:
        """
        Get daily attendance statistics for the last N days
        Args:
            db: Database session
            days: Number of days to retrieve stats for
        Returns:
            List of dictionaries containing daily attendance stats
        """
        from sqlalchemy import func
        from datetime import timedelta
        
        # Calculate the date range
        end_date = date.today()
        start_date = end_date - timedelta(days=days-1)
        
        # Query attendance counts grouped by date
        attendance_counts = db.query(
            Attendance.date,
            func.count(Attendance.id).label('count')
        ).filter(
            Attendance.date >= start_date,
            Attendance.date <= end_date
        ).group_by(Attendance.date).all()
        
        # Create a dictionary of dates with attendance counts
        date_counts = {item.date: item.count for item in attendance_counts}
        
        # Generate the complete list of dates in the range
        from datetime import timedelta
        date_list = []
        current_date = start_date
        while current_date <= end_date:
            present_count = date_counts.get(current_date, 0)
            # Estimate absent count (this is approximate since we don't know total enrolled)
            total_students = db.query(Student).count()
            absent_count = max(0, total_students - present_count)
            
            date_list.append({
                "date": current_date.strftime("%Y-%m-%d"),
                "present_count": present_count,
                "absent_count": absent_count
            })
            current_date += timedelta(days=1)
        
        return date_list
    
    def export_attendance_to_csv(self, db: Session, filepath: str, start_date: date, end_date: date) -> bool:
        """
        Export attendance data to CSV file
        Args:
            db: Database session
            filepath: Path to save the CSV file
            start_date: Start date for export
            end_date: End date for export
        Returns:
            Boolean indicating success
        """
        import csv
        from os import makedirs
        from os.path import dirname
        
        try:
            # Create directory if it doesn't exist
            makedirs(dirname(filepath), exist_ok=True)
            
            # Get attendance records for the date range
            attendance_records = db.query(Attendance, Student).join(Student).filter(
                Attendance.date >= start_date,
                Attendance.date <= end_date
            ).all()
            
            # Write to CSV
            with open(filepath, 'w', newline='') as csvfile:
                fieldnames = ['Date', 'Time', 'Student Name', 'Registration No.', 'Department', 'Subject', 'Confidence Score']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for attendance, student in attendance_records:
                    writer.writerow({
                        'Date': attendance.date,
                        'Time': attendance.time,
                        'Student Name': student.name,
                        'Registration No.': student.reg_no,
                        'Department': student.department,
                        'Subject': attendance.subject,
                        'Confidence Score': attendance.confidence_score or 0.0
                    })
            
            return True
        except Exception as e:
            print(f"Error exporting attendance to CSV: {str(e)}")
            return False