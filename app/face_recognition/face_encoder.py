import numpy as np
import cv2
import json
from typing import List, Optional
from PIL import Image
import base64
from io import BytesIO

# DeepFace import will be handled inside methods to avoid startup issues
DEEPFACE_AVAILABLE = False

def check_deepface_availability():
    """Check if DeepFace is available and import it"""
    global DEEPFACE_AVAILABLE
    if not DEEPFACE_AVAILABLE:
        try:
            from deepface import DeepFace
            globals()['DeepFace'] = DeepFace  # Make it available globally
            DEEPFACE_AVAILABLE = True
        except ImportError:
            print("Warning: DeepFace not available. Face recognition features will be limited.")
            print("To enable full face recognition, install with: pip install deepface")
        except AttributeError as e:
            print(f"Warning: DeepFace has compatibility issues: {e}")
            print("Face recognition features will be limited.")
            print("To enable full face recognition, ensure compatible versions of TensorFlow and related packages.")
        except Exception as e:
            print(f"Warning: Unexpected error importing DeepFace: {e}")
            print("Face recognition features will be limited.")

class FaceEncoder:
    def __init__(self, model_name="Facenet"):
        """
        Initialize the face encoder with a specific model
        Args:
            model_name: Name of the model to use for face encoding ('Facenet', 'VGG-Face', etc.)
        """
        self.model_name = model_name
        
        # Check availability but don't force import on init
        if not DEEPFACE_AVAILABLE:
            print(f"Warning: Face encoding functionality limited. {model_name} model not available without DeepFace.")
        
    def encode_face(self, image_array):
        """
        Generate face encoding from an image array
        Args:
            image_array: numpy array representing the face image
        Returns:
            Face encoding as a list of floats
        """
        # Try to import DeepFace at runtime
        check_deepface_availability()
        
        if not DEEPFACE_AVAILABLE:
            # Fallback implementation when DeepFace is not available
            # This is a simplified approach that just returns a dummy encoding
            # based on basic image properties
            try:
                # Create a simple encoding based on image properties
                # This is just a fallback and not a real face encoding
                height, width, channels = image_array.shape
                avg_color = np.mean(image_array, axis=(0, 1))
                
                # Create a simple signature based on image dimensions and average color
                # This is NOT a real face encoding, just a placeholder
                encoding = [
                    float(height),
                    float(width),
                    float(channels),
                    float(avg_color[0]),
                    float(avg_color[1]),
                    float(avg_color[2])
                ]
                return encoding
            except Exception as e:
                print(f"Error encoding face with fallback method: {str(e)}")
                return None
        
        try:
            # Use DeepFace to generate face embedding
            encodings = DeepFace.represent(
                img_path=image_array,
                model_name=self.model_name,
                enforce_detection=False  # Allow processing even if face isn't perfectly centered
            )
            
            # Extract the first encoding (in case multiple faces are detected)
            if encodings:
                encoding = encodings[0]['embedding']
                return encoding
            
            return None
        except Exception as e:
            print(f"Error encoding face: {str(e)}")
            return None
    
    def encode_face_from_base64(self, base64_str):
        """
        Generate face encoding directly from base64 image string
        Args:
            base64_str: base64 encoded image string
        Returns:
            Face encoding as a list of floats
        """
        try:
            # Decode base64 string to numpy array
            image_array = self.base64_to_array(base64_str)
            
            # Encode the face
            encoding = self.encode_face(image_array)
            return encoding
        except Exception as e:
            print(f"Error encoding face from base64: {str(e)}")
            return None
    
    def base64_to_array(self, base64_str):
        """
        Convert base64 string to numpy array
        Args:
            base64_str: base64 encoded image string (without data URI prefix)
        Returns:
            numpy array representing the image
        """
        # Remove data URI prefix if present
        if base64_str.startswith('data:image'):
            base64_str = base64_str.split(',')[1]
        
        # Decode base64 string
        image_bytes = base64.b64decode(base64_str)
        image = Image.open(BytesIO(image_bytes))
        
        # Convert to numpy array (RGB to BGR for OpenCV)
        image_array = np.array(image)
        return image_array
    
    def compare_encodings(self, encoding1, encoding2, threshold=0.6):
        """
        Compare two face encodings to determine if they belong to the same person
        Args:
            encoding1: First face encoding
            encoding2: Second face encoding
            threshold: Maximum distance threshold for considering faces as same
        Returns:
            Tuple of (match: bool, distance: float)
        """
        if encoding1 is None or encoding2 is None:
            return False, float('inf')
        
        # Calculate Euclidean distance between encodings
        distance = np.linalg.norm(np.array(encoding1) - np.array(encoding2))
        
        # Check if distance is below threshold
        match = distance <= threshold
        
        return match, distance
    
    def serialize_encoding(self, encoding):
        """
        Serialize face encoding to string for storage
        Args:
            encoding: Face encoding as a list of floats
        Returns:
            JSON string representation of the encoding
        """
        if encoding is None:
            return None
        return json.dumps(encoding)
    
    def deserialize_encoding(self, serialized_encoding):
        """
        Deserialize face encoding from string
        Args:
            serialized_encoding: JSON string representation of the encoding
        Returns:
            Face encoding as a list of floats
        """
        if serialized_encoding is None:
            return None
        return json.loads(serialized_encoding)