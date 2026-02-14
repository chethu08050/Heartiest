import cv2
import numpy as np
from PIL import Image
import base64
from io import BytesIO

class FaceDetector:
    def __init__(self):
        # Load the Haar Cascade classifier for face detection
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
    def detect_faces(self, image_array):
        """
        Detect faces in an image array
        Args:
            image_array: numpy array representing the image
        Returns:
            List of tuples containing (x, y, w, h) coordinates of detected faces
        """
        # Convert to grayscale for face detection
        gray = cv2.cvtColor(image_array, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30),
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        return faces
    
    def crop_face(self, image_array, x, y, w, h):
        """
        Crop face from the image based on coordinates
        Args:
            image_array: numpy array representing the image
            x, y, w, h: coordinates of the face rectangle
        Returns:
            Cropped face as numpy array
        """
        # Add padding to the face region to improve recognition
        padding = 30
        height, width = image_array.shape[:2]
        
        x_start = max(0, x - padding)
        y_start = max(0, y - padding)
        x_end = min(width, x + w + padding)
        y_end = min(height, y + h + padding)
        
        cropped_face = image_array[y_start:y_end, x_start:x_end]
        return cropped_face
    
    def decode_base64_image(self, base64_str):
        """
        Decode base64 string to numpy array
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
        image_array = cv2.cvtColor(image_array, cv2.COLOR_RGB2BGR)
        
        return image_array