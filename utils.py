from datetime import datetime
from typing import Dict

def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    """Calculate Body Mass Index."""
    height_m = height_cm / 100
    return weight_kg / (height_m ** 2)

def get_bmi_category(bmi: float) -> str:
    """Get BMI category."""
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal weight"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"

def validate_user_input(profile: Dict) -> tuple:
    """Validate user input data."""
    errors = []
    
    # Age validation
    if profile['age'] < 13 or profile['age'] > 100:
        errors.append("Age must be between 13 and 100 years")
    
    # Weight validation (in kg)
    if profile['weight'] < 30 or profile['weight'] > 300:
        errors.append("Weight must be between 30 and 300 kg")
    
    # Height validation (in cm)
    if profile['height'] < 100 or profile['height'] > 250:
        errors.append("Height must be between 100 and 250 cm")
    
    # Timeline validation
    if profile['timeline'] < 1 or profile['timeline'] > 52:
        errors.append("Timeline must be between 1 and 52 weeks")
    
    # Target goal validation
    if not profile['target_goal'] or len(profile['target_goal'].strip()) < 5:
        errors.append("Please provide a clear target goal")
    
    is_valid = len(errors) == 0
    return is_valid, errors

def format_date(date_str: str) -> str:
    """Format ISO date string to readable format."""
    try:
        dt = datetime.fromisoformat(date_str)
        return dt.strftime("%B %d, %Y at %I:%M %p")
    except:
        return date_str

def calculate_progress_percentage(current_weight: float, start_weight: float, target_weight: float) -> float:
    """Calculate progress percentage towards goal."""
    if start_weight == target_weight:
        return 100.0
    
    total_change_needed = abs(target_weight - start_weight)
    current_change = abs(current_weight - start_weight)
    
    if total_change_needed == 0:
        return 0.0
    
    percentage = (current_change / total_change_needed) * 100
    return min(percentage, 100.0)

def get_image_mime_type(filename: str) -> str:
    """Get MIME type from filename."""
    ext = filename.lower().split('.')[-1]
    mime_types = {
        'jpg': 'image/jpeg',
        'jpeg': 'image/jpeg',
        'png': 'image/png',
        'gif': 'image/gif',
        'webp': 'image/webp'
    }
    return mime_types.get(ext, 'image/jpeg')
