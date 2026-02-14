import cv2
import numpy as np
from datetime import datetime, date
import os
from typing import Tuple, Optional
import re

def save_face_image(face_array, student_reg_no: str, image_count: int) -> str:
    """
    Save face image to uploads directory
    Args:
        face_array: numpy array representing the face image
        student_reg_no: Registration number of the student
        image_count: Counter for the image
    Returns:
        Path to the saved image
    """
    # Create uploads/faces directory if it doesn't exist
    os.makedirs("uploads/faces", exist_ok=True)
    
    # Generate filename
    filename = f"{student_reg_no}_face_{image_count}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    filepath = os.path.join("uploads/faces", filename)
    
    # Save the image
    cv2.imwrite(filepath, face_array)
    return filepath

def validate_image_format(base64_str: str) -> bool:
    """
    Validate if the base64 string is a valid image format
    Args:
        base64_str: base64 encoded image string
    Returns:
        Boolean indicating if the format is valid
    """
    # Check if it starts with a valid image data URI
    valid_formats = ['data:image/jpeg', 'data:image/jpg', 'data:image/png', 'data:image/webp']
    
    for fmt in valid_formats:
        if base64_str.startswith(fmt):
            return True
    
    # If no data URI, assume it's raw base64
    try:
        # Basic check for valid base64 characters
        if re.match(r'^[A-Za-z0-9+/]*={0,2}$', base64_str.replace('\n', '').replace('\r', '')):
            return True
    except:
        pass
    
    return False

def calculate_age_from_birthdate(birthdate: date) -> int:
    """
    Calculate age from birthdate
    Args:
        birthdate: Birth date
    Returns:
        Age in years
    """
    today = date.today()
    age = today.year - birthdate.year
    
    # Adjust if birthday hasn't occurred this year yet
    if today.month < birthdate.month or (today.month == birthdate.month and today.day < birthdate.day):
        age -= 1
    
    return age

def normalize_face_image(image_array, target_size: Tuple[int, int] = (160, 160)) -> np.ndarray:
    """
    Normalize face image to a standard size
    Args:
        image_array: numpy array representing the image
        target_size: Target size for normalization
    Returns:
        Normalized image array
    """
    # Resize image to target size
    resized = cv2.resize(image_array, target_size)
    
    # Normalize pixel values to [0, 1] range
    normalized = resized.astype(np.float32) / 255.0
    
    return normalized

def detect_lighting_conditions(image_array) -> str:
    """
    Detect lighting conditions in an image
    Args:
        image_array: numpy array representing the image
    Returns:
        Lighting condition ('good', 'dim', 'bright', 'backlit')
    """
    # Convert to grayscale
    gray = cv2.cvtColor(image_array, cv2.COLOR_BGR2GRAY)
    
    # Calculate mean brightness
    mean_brightness = np.mean(gray)
    
    # Calculate standard deviation for contrast
    std_dev = np.std(gray)
    
    # Classify lighting conditions
    if mean_brightness < 50:
        return 'dim'
    elif mean_brightness > 200:
        return 'bright'
    elif std_dev < 20:  # Low contrast might indicate backlit conditions
        return 'backlit'
    else:
        return 'good'

def is_face_clear(image_array) -> bool:
    """
    Check if the face in the image is clear enough for recognition
    Args:
        image_array: numpy array representing the image
    Returns:
        Boolean indicating if face is clear
    """
    # Convert to grayscale
    gray = cv2.cvtColor(image_array, cv2.COLOR_BGR2GRAY)
    
    # Calculate Laplacian variance for sharpness
    laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
    
    # A threshold for sharpness (this value may need adjustment)
    sharpness_threshold = 100
    
    return laplacian_var > sharpness_threshold