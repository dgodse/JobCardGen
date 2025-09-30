import re
from datetime import datetime, date
from typing import Optional, Union

def validate_phone_number(phone: str) -> bool:
    """Validate phone number format"""
    if not phone:
        return True  # Phone is optional
    
    # Remove spaces and special characters
    cleaned = re.sub(r'[^\d]', '', phone)
    
    # Check if it's a valid Indian phone number (10 digits)
    return len(cleaned) == 10 and cleaned.isdigit()

def validate_email(email: str) -> bool:
    """Validate email format"""
    if not email:
        return True  # Email is optional
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_wo_number(wo_number: Union[str, int]) -> bool:
    """Validate work order number"""
    try:
        num = int(wo_number)
        return num > 0
    except (ValueError, TypeError):
        return False

def format_currency(amount: float) -> str:
    """Format amount as Indian currency"""
    return f"₹ {amount:,.2f}"

def format_date(date_obj: Union[date, datetime, str]) -> str:
    """Format date in DD/MM/YYYY format"""
    if isinstance(date_obj, str):
        try:
            date_obj = datetime.strptime(date_obj, '%Y-%m-%d').date()
        except ValueError:
            return date_obj
    
    if isinstance(date_obj, datetime):
        date_obj = date_obj.date()
    
    if isinstance(date_obj, date):
        return date_obj.strftime('%d/%m/%Y')
    
    return str(date_obj)

def parse_date(date_str: str) -> Optional[date]:
    """Parse date string to date object"""
    if not date_str:
        return None
    
    # Try different date formats
    formats = ['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y', '%Y/%m/%d']
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt).date()
        except ValueError:
            continue
    
    return None

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe file system usage"""
    # Remove or replace invalid characters
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    # Remove multiple consecutive underscores
    filename = re.sub(r'_+', '_', filename)
    
    # Remove leading/trailing underscores and spaces
    filename = filename.strip('_ ')
    
    # Ensure filename is not empty
    if not filename:
        filename = 'untitled'
    
    return filename

def calculate_payment(qty: int, rate: float) -> float:
    """Calculate payment (qty * rate)"""
    try:
        return float(qty) * float(rate)
    except (ValueError, TypeError):
        return 0.0

def format_boolean_options(options_dict: dict) -> str:
    """Format boolean options as comma-separated string"""
    selected = [key for key, value in options_dict.items() if value]
    return ', '.join(selected) if selected else 'None'

def validate_positive_number(value: Union[str, int, float]) -> bool:
    """Validate if value is a positive number"""
    try:
        num = float(value)
        return num >= 0
    except (ValueError, TypeError):
        return False

def validate_required_field(value: str) -> bool:
    """Validate if required field is not empty"""
    return bool(value and value.strip())

def clean_text_input(text: str) -> str:
    """Clean and normalize text input"""
    if not text:
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text.strip())
    
    # Remove potentially harmful characters for database
    text = re.sub(r'[<>"\']', '', text)
    
    return text

def generate_report_summary(job_cards: list) -> dict:
    """Generate summary statistics for job cards"""
    if not job_cards:
        return {
            'total_jobs': 0,
            'total_revenue': 0.0,
            'avg_job_value': 0.0,
            'total_customers': 0
        }
    
    total_revenue = 0.0
    customers = set()
    
    for card in job_cards:
        if card.get('job_details'):
            for detail in card['job_details']:
                total_revenue += detail.get('payment', 0)
        
        if card.get('customer_name'):
            customers.add(card['customer_name'].lower().strip())
    
    avg_job_value = total_revenue / len(job_cards) if job_cards else 0.0
    
    return {
        'total_jobs': len(job_cards),
        'total_revenue': total_revenue,
        'avg_job_value': avg_job_value,
        'total_customers': len(customers)
    }

def validate_job_card_data(data: dict) -> list:
    """Validate job card data and return list of errors"""
    errors = []
    
    # Required fields
    required_fields = ['customer_name', 'job_name']
    for field in required_fields:
        if not validate_required_field(data.get(field, '')):
            errors.append(f"{field.replace('_', ' ').title()} is required")
    
    # Validate W.O. number
    if not validate_wo_number(data.get('wo_number', '')):
        errors.append("Valid W.O. Number is required")
    
    # Validate phone number if provided
    if data.get('contact_no') and not validate_phone_number(data.get('contact_no')):
        errors.append("Invalid phone number format")
    
    # Validate positive numbers
    numeric_fields = ['final_qty', 'paper_required', 'no_of_colours']
    for field in numeric_fields:
        value = data.get(field, 0)
        if not validate_positive_number(value):
            errors.append(f"{field.replace('_', ' ').title()} must be a positive number")
    
    # Validate job details
    job_details = data.get('job_details', [])
    for i, detail in enumerate(job_details):
        if not validate_required_field(detail.get('description', '')):
            errors.append(f"Job detail {i+1}: Description is required")
        if not validate_positive_number(detail.get('qty', 0)):
            errors.append(f"Job detail {i+1}: Quantity must be positive")
        if not validate_positive_number(detail.get('rate', 0)):
            errors.append(f"Job detail {i+1}: Rate must be positive")
    
    return errors
