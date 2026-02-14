from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, datetime
import json

from app.models import Student
from app.schemas import StudentCreate, Student
from app.face_recognition.face_encoder import FaceEncoder
from app.face_recognition.utils import is_face_clear, detect_lighting_conditions

class StudentService:
    def __init__(self):
        self.face_encoder = FaceEncoder()
    
    def create_student(self, db: Session, student_data: StudentCreate, face_image: str) -> Student:
        """
        Create a new student with face encoding
        Args:
            db: Database session
            student_data: Student information
            face_image: Base64 encoded face image
        Returns:
            Created Student object
        """
        # Encode the face from the image
        face_encoding = self.face_encoder.encode_face_from_base64(face_image)
        
        if face_encoding is None:
            raise ValueError("Could not encode face from the provided image")
        
        # Serialize the face encoding for storage
        serialized_encoding = self.face_encoder.serialize_encoding(face_encoding)
        
        # Create new student record
        db_student = Student(
            name=student_data.name,
            reg_no=student_data.reg_no,
            department=student_data.department,
            face_encoding=serialized_encoding
        )
        
        db.add(db_student)
        db.commit()
        db.refresh(db_student)
        
        return db_student
    
    def get_student_by_id(self, db: Session, student_id: int) -> Optional[Student]:
        """
        Get student by ID
        Args:
            db: Database session
            student_id: ID of the student
        Returns:
            Student object or None if not found
        """
        return db.query(Student).filter(Student.id == student_id).first()
    
    def get_student_by_reg_no(self, db: Session, reg_no: str) -> Optional[Student]:
        """
        Get student by registration number
        Args:
            db: Database session
            reg_no: Registration number of the student
        Returns:
            Student object or None if not found
        """
        return db.query(Student).filter(Student.reg_no == reg_no).first()
    
    def get_all_students(self, db: Session) -> List[Student]:
        """
        Get all students
        Args:
            db: Database session
        Returns:
            List of all Student objects
        """
        return db.query(Student).all()
    
    def get_face_encodings_for_matching(self, db: Session) -> List[tuple]:
        """
        Get all face encodings and corresponding student IDs for face matching
        Args:
            db: Database session
        Returns:
            List of tuples containing (deserialized_encoding, student_id)
        """
        students = db.query(Student).all()
        encodings_with_ids = []
        
        for student in students:
            # Deserialize the stored encoding
            encoding = self.face_encoder.deserialize_encoding(student.face_encoding)
            if encoding:
                encodings_with_ids.append((encoding, student.id))
        
        return encodings_with_ids
    
    def validate_face_image(self, face_image: str) -> tuple[bool, str]:
        """
        Validate face image quality
        Args:
            face_image: Base64 encoded face image
        Returns:
            Tuple of (is_valid, message)
        """
        try:
            # Decode the image
            image_array = self.face_encoder.base64_to_array(face_image)
            
            # Check if face is clear enough
            if not is_face_clear(image_array):
                return False, "Face image is not clear enough for recognition. Please retake the photo."
            
            # Check lighting conditions
            lighting_condition = detect_lighting_conditions(image_array)
            if lighting_condition != 'good':
                if lighting_condition == 'dim':
                    return False, "Image is too dark. Please use better lighting."
                elif lighting_condition == 'bright':
                    return False, "Image is too bright. Please adjust lighting."
                elif lighting_condition == 'backlit':
                    return False, "Image is backlit. Please ensure light is in front of the face."
            
            # Try to encode the face to ensure it's detectable
            encoding = self.face_encoder.encode_face_from_base64(face_image)
            if encoding is None:
                return False, "No face detected in the image. Please ensure your face is clearly visible."
            
            return True, "Face image is valid."
        
        except Exception as e:
            return False, f"Error validating face image: {str(e)}"
    
    def delete_student(self, db: Session, student_id: int) -> bool:
        """
        Delete a student by ID
        Args:
            db: Database session
            student_id: ID of the student to delete
        Returns:
            Boolean indicating success
        """
        student = db.query(Student).filter(Student.id == student_id).first()
        if student:
            db.delete(student)
            db.commit()
            return True
        return False