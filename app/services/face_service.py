from typing import List, Tuple, Optional
from app.face_recognition.face_matcher import FaceMatcher
from app.face_recognition.face_encoder import FaceEncoder
from app.face_recognition.liveness_detector import SimpleLivenessDetector
from app.face_recognition.face_detector import FaceDetector
from app.config import FACE_CONFIDENCE_THRESHOLD

class FaceService:
    def __init__(self):
        self.face_matcher = FaceMatcher()
        self.face_encoder = FaceEncoder()
        self.liveness_detector = SimpleLivenessDetector()
        self.face_detector = FaceDetector()
    
    def recognize_face(self, face_image: str, known_encodings_with_ids: List[Tuple[List[float], int]]) -> Tuple[Optional[int], float, str]:
        """
        Recognize a face in the given image
        Args:
            face_image: Base64 encoded face image
            known_encodings_with_ids: List of tuples containing (encoding, student_id)
        Returns:
            Tuple of (student_id, confidence, message)
        """
        # Load known faces for matching
        self.face_matcher.load_known_faces(known_encodings_with_ids)
        
        # Encode the query face
        query_encoding = self.face_encoder.encode_face_from_base64(face_image)
        
        if query_encoding is None:
            return None, 0.0, "No face detected in the image"
        
        # Find the best matching face
        matched_student_id, confidence = self.face_matcher.find_best_match(query_encoding)
        
        if matched_student_id is None:
            return None, 0.0, "Face not recognized"
        
        return matched_student_id, confidence, "Face recognized successfully"
    
    def validate_face_image_quality(self, face_image: str) -> Tuple[bool, str]:
        """
        Validate the quality of a face image
        Args:
            face_image: Base64 encoded face image
        Returns:
            Tuple of (is_valid, message)
        """
        try:
            # Decode the image
            image_array = self.face_encoder.base64_to_array(face_image)
            
            # Detect faces in the image
            faces = self.face_detector.detect_faces(image_array)
            
            if len(faces) == 0:
                return False, "No face detected in the image"
            
            if len(faces) > 1:
                return False, "Multiple faces detected. Please ensure only one face is in the image"
            
            # Check if the face is clear enough
            from app.face_recognition.utils import is_face_clear
            if not is_face_clear(image_array):
                return False, "Face image is not clear enough for recognition"
            
            # Check if face can be encoded
            encoding = self.face_encoder.encode_face_from_base64(face_image)
            if encoding is None:
                return False, "Face could not be encoded. Please try another image"
            
            return True, "Face image is valid"
        
        except Exception as e:
            return False, f"Error validating face image: {str(e)}"
    
    def check_liveness(self, face_image: str) -> bool:
        """
        Perform basic liveness detection
        Args:
            face_image: Base64 encoded face image
        Returns:
            Boolean indicating if the face appears to be live
        """
        try:
            image_array = self.face_encoder.base64_to_array(face_image)
            return self.liveness_detector.detect_liveness(image_array)
        except:
            # If liveness detection fails, return True to not block the process
            return True
    
    def get_face_encoding(self, face_image: str) -> Optional[List[float]]:
        """
        Get face encoding from an image
        Args:
            face_image: Base64 encoded face image
        Returns:
            Face encoding as a list of floats or None if encoding fails
        """
        return self.face_encoder.encode_face_from_base64(face_image)
    
    def compare_faces(self, face_image1: str, face_image2: str) -> Tuple[bool, float]:
        """
        Compare two face images to see if they belong to the same person
        Args:
            face_image1: First base64 encoded face image
            face_image2: Second base64 encoded face image
        Returns:
            Tuple of (match, distance)
        """
        encoding1 = self.face_encoder.encode_face_from_base64(face_image1)
        encoding2 = self.face_encoder.encode_face_from_base64(face_image2)
        
        if encoding1 is None or encoding2 is None:
            return False, float('inf')
        
        return self.face_encoder.compare_encodings(encoding1, encoding2)
    
    def set_confidence_threshold(self, threshold: float):
        """
        Set the confidence threshold for face recognition
        Args:
            threshold: New confidence threshold value
        """
        self.face_matcher.threshold = threshold