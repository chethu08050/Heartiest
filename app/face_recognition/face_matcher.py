import numpy as np
from typing import List, Tuple, Dict, Optional
from app.face_recognition.face_encoder import FaceEncoder
from app.config import FACE_CONFIDENCE_THRESHOLD

class FaceMatcher:
    def __init__(self):
        self.face_encoder = FaceEncoder()
        self.known_encodings = []
        self.known_student_ids = []
        self.threshold = FACE_CONFIDENCE_THRESHOLD
    
    def add_known_face(self, encoding, student_id: int):
        """
        Add a known face encoding to the matcher
        Args:
            encoding: Face encoding vector
            student_id: ID of the student associated with this face
        """
        self.known_encodings.append(encoding)
        self.known_student_ids.append(student_id)
    
    def load_known_faces(self, students_data: List[Tuple[List[float], int]]):
        """
        Load multiple known faces at once
        Args:
            students_data: List of tuples containing (encoding, student_id)
        """
        self.known_encodings = []
        self.known_student_ids = []
        
        for encoding, student_id in students_data:
            self.known_encodings.append(encoding)
            self.known_student_ids.append(student_id)
    
    def find_best_match(self, query_encoding: List[float]) -> Tuple[Optional[int], float]:
        """
        Find the best matching face in the known faces
        Args:
            query_encoding: Face encoding to match against known faces
        Returns:
            Tuple of (best_match_student_id, confidence_score) or (None, 0.0) if no match
        """
        if not self.known_encodings or not query_encoding:
            return None, 0.0
        
        # Calculate distances to all known encodings
        distances = []
        for known_encoding in self.known_encodings:
            distance = np.linalg.norm(np.array(query_encoding) - np.array(known_encoding))
            distances.append(distance)
        
        # Find the minimum distance
        min_distance = min(distances)
        min_index = distances.index(min_distance)
        
        # Convert distance to similarity score (lower distance = higher similarity)
        # Normalize to 0-1 scale where 1 is perfect match
        confidence = max(0.0, 1.0 - (min_distance / 2.0))  # Assuming max possible distance is around 2.0 for Facenet
        
        # Check if the match exceeds the threshold
        if confidence >= self.threshold:
            matched_student_id = self.known_student_ids[min_index]
            return matched_student_id, confidence
        else:
            return None, 0.0
    
    def is_known_person(self, query_encoding: List[float]) -> bool:
        """
        Check if the given encoding belongs to a known person
        Args:
            query_encoding: Face encoding to check
        Returns:
            Boolean indicating if the face is recognized
        """
        matched_id, confidence = self.find_best_match(query_encoding)
        return matched_id is not None
    
    def get_all_matches(self, query_encoding: List[float], threshold: float = None) -> List[Tuple[int, float]]:
        """
        Get all matches above a certain threshold
        Args:
            query_encoding: Face encoding to match against known faces
            threshold: Minimum confidence threshold (uses default if None)
        Returns:
            List of tuples containing (student_id, confidence_score)
        """
        if threshold is None:
            threshold = self.threshold
            
        if not self.known_encodings or not query_encoding:
            return []
        
        matches = []
        for i, known_encoding in enumerate(self.known_encodings):
            distance = np.linalg.norm(np.array(query_encoding) - np.array(known_encoding))
            confidence = max(0.0, 1.0 - (distance / 2.0))
            
            if confidence >= threshold:
                matches.append((self.known_student_ids[i], confidence))
        
        # Sort by confidence score (highest first)
        matches.sort(key=lambda x: x[1], reverse=True)
        return matches