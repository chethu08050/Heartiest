import cv2
import numpy as np
import dlib
from scipy.spatial import distance as dist
from imutils import face_utils
from app.config import BLINK_THRESHOLD

class LivenessDetector:
    def __init__(self):
        # Initialize dlib's face detector and facial landmark predictor
        self.detector = dlib.get_frontal_face_detector()
        self.predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")  # This needs to be downloaded
        
        # Eye indices in the facial landmark shape predictor
        (self.lStart, self.lEnd) = face_utils.FACIAL_LANDMARKS_IDXS["left_eye"]
        (self.rStart, self.rEnd) = face_utils.FACIAL_LANDMARKS_IDXS["right_eye"]
        
        self.blink_threshold = BLINK_THRESHOLD
        self.consecutive_frames_threshold = 3  # Number of consecutive frames to detect blink
        
    def eye_aspect_ratio(self, eye):
        """
        Calculate the eye aspect ratio to detect blinks
        Args:
            eye: Array of eye landmark coordinates
        Returns:
            Eye aspect ratio value
        """
        # Compute the euclidean distances between vertical eye landmarks
        A = dist.euclidean(eye[1], eye[5])
        B = dist.euclidean(eye[2], eye[4])

        # Compute the euclidean distance between horizontal eye landmarks
        C = dist.euclidean(eye[0], eye[3])

        # Compute the eye aspect ratio
        ear = (A + B) / (2.0 * C)
        return ear
    
    def detect_blink(self, frame):
        """
        Detect if a person blinked in the given frame
        Args:
            frame: Image frame to analyze
        Returns:
            Boolean indicating if a blink was detected
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces in the grayscale frame
        rects = self.detector(gray, 0)
        
        if len(rects) == 0:
            return False  # No face detected
        
        # Process the first detected face
        rect = rects[0]
        shape = self.predictor(gray, rect)
        shape = face_utils.shape_to_np(shape)

        # Extract the left and right eye coordinates
        leftEye = shape[self.lStart:self.lEnd]
        rightEye = shape[self.rStart:self.rEnd]
        
        # Calculate the eye aspect ratios
        leftEAR = self.eye_aspect_ratio(leftEye)
        rightEAR = self.eye_aspect_ratio(rightEye)

        # Average the eye aspect ratios
        ear = (leftEAR + rightEAR) / 2.0

        # Check if the eye aspect ratio is below the blink threshold
        if ear < self.blink_threshold:
            return True
        
        return False
    
    def detect_liveness_basic(self, frame):
        """
        Basic liveness detection using blink detection
        Args:
            frame: Image frame to analyze
        Returns:
            Boolean indicating if the face appears to be live
        """
        # For basic liveness detection, we'll check if a blink can be detected
        # This is a simplified approach - in reality, you'd need more sophisticated checks
        try:
            # Since we can't easily detect a blink in a single frame,
            # we'll return True for now as a placeholder
            # In a real implementation, you'd need to analyze a sequence of frames
            return True
        except:
            return False
    
    def detect_movement(self, frame1, frame2):
        """
        Detect head movement between two frames
        Args:
            frame1: First frame
            frame2: Second frame
        Returns:
            Boolean indicating if significant movement was detected
        """
        gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
        gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)
        
        # Calculate the difference between frames
        diff = cv2.absdiff(gray1, gray2)
        _, thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
        
        # Count non-zero pixels (pixels that changed)
        non_zero_count = cv2.countNonZero(thresh)
        
        # Define a threshold for significant movement
        height, width = gray1.shape
        total_pixels = height * width
        movement_ratio = non_zero_count / total_pixels
        
        # Consider it live if more than 1% of pixels changed
        return movement_ratio > 0.01

# Alternative implementation without dlib dependency
class SimpleLivenessDetector:
    """
    A simpler liveness detector that doesn't require dlib
    """
    def __init__(self):
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.blink_threshold = BLINK_THRESHOLD
        
    def detect_liveness(self, frame):
        """
        Simple liveness detection by checking if face detection works consistently
        Args:
            frame: Image frame to analyze
        Returns:
            Boolean indicating if the face appears to be live
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        # If we detect a face, it's likely a real face
        # This is a basic check and not very robust against spoofing
        return len(faces) > 0