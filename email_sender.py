import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from typing import Optional
import os
import re
import ssl

def validate_email(email: str) -> bool:
    """Validate email format and prevent header injection"""
    if not email or '\n' in email or '\r' in email:
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def send_job_card_email(
    recipient_email: str,
    wo_number: str,
    customer_name: str,
    pdf_content: bytes,
    subject: Optional[str] = None
) -> tuple[bool, str]:
    """
    Send job card PDF via email
    
    Returns:
        tuple[bool, str]: (success, message)
    """
    # Validate recipient email
    recipient_email = recipient_email.strip()
    if not validate_email(recipient_email):
        return False, "Invalid email address format"
    
    # Get SMTP settings from environment variables
    smtp_server = os.getenv('SMTP_SERVER')
    smtp_port = os.getenv('SMTP_PORT', '587')
    smtp_username = os.getenv('SMTP_USERNAME')
    smtp_password = os.getenv('SMTP_PASSWORD')
    sender_email = os.getenv('SMTP_SENDER_EMAIL', smtp_username)
    
    # Validate SMTP configuration
    if not all([smtp_server, smtp_username, smtp_password]):
        return False, "Email configuration not set. Please configure SMTP settings in secrets."
    
    try:
        port = int(smtp_port)
        context = ssl.create_default_context()
        # Create message
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg['Subject'] = subject or f"Job Card {wo_number} - {customer_name}"
        
        # Email body
        body = f"""
Dear {customer_name},

Please find attached the job card for Work Order: {wo_number}

This is an automated email from Kashica Job Card Management System.

Thank you for your business!

Best regards,
Kashica Team
"""
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Attach PDF
        safe_wo_number = wo_number.replace('/', '-')
        pdf_attachment = MIMEApplication(pdf_content, _subtype='pdf')
        pdf_attachment.add_header(
            'Content-Disposition', 
            'attachment', 
            filename=f'job_card_{safe_wo_number}.pdf'
        )
        msg.attach(pdf_attachment)
        
        # Send email
        if port == 465:
            # Use SMTP_SSL for port 465
            with smtplib.SMTP_SSL(smtp_server, port, context=context) as server:
                server.login(smtp_username, smtp_password)
                server.send_message(msg)
        else:
            # Use STARTTLS for port 587 or others
            with smtplib.SMTP(smtp_server, port) as server:
                server.starttls(context=context)
                server.login(smtp_username, smtp_password)
                server.send_message(msg)
        
        return True, f"Email sent successfully to {recipient_email}"
        
    except smtplib.SMTPAuthenticationError:
        return False, "Email authentication failed. Please check your SMTP credentials."
    except smtplib.SMTPException:
        return False, "Failed to send email. Please check your SMTP configuration."
    except Exception:
        return False, "An error occurred while sending the email. Please try again."


def send_bulk_job_cards_email(
    recipient_email: str,
    zip_content: bytes,
    wo_numbers: list,
    subject: Optional[str] = None
) -> tuple[bool, str]:
    """
    Send multiple job cards as a ZIP file via email
    
    Returns:
        tuple[bool, str]: (success, message)
    """
    # Validate recipient email
    recipient_email = recipient_email.strip()
    if not validate_email(recipient_email):
        return False, "Invalid email address format"
    
    # Get SMTP settings from environment variables
    smtp_server = os.getenv('SMTP_SERVER')
    smtp_port = os.getenv('SMTP_PORT', '587')
    smtp_username = os.getenv('SMTP_USERNAME')
    smtp_password = os.getenv('SMTP_PASSWORD')
    sender_email = os.getenv('SMTP_SENDER_EMAIL', smtp_username)
    
    # Validate SMTP configuration
    if not all([smtp_server, smtp_username, smtp_password]):
        return False, "Email configuration not set. Please configure SMTP settings in secrets."
    
    try:
        port = int(smtp_port)
        context = ssl.create_default_context()
        # Create message
        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg['Subject'] = subject or f"Job Cards Export - {len(wo_numbers)} Work Orders"
        
        # Email body
        wo_list = ", ".join(map(str, wo_numbers))
        body = f"""
Dear Customer,

Please find attached a ZIP file containing {len(wo_numbers)} job cards.

Work Orders included: {wo_list}

This is an automated email from Kashica Job Card Management System.

Thank you for your business!

Best regards,
Kashica Team
"""
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Attach ZIP
        zip_attachment = MIMEApplication(zip_content, _subtype='zip')
        zip_attachment.add_header(
            'Content-Disposition', 
            'attachment', 
            filename='job_cards_export.zip'
        )
        msg.attach(zip_attachment)
        
        # Send email
        if port == 465:
            # Use SMTP_SSL for port 465
            with smtplib.SMTP_SSL(smtp_server, port, context=context) as server:
                server.login(smtp_username, smtp_password)
                server.send_message(msg)
        else:
            # Use STARTTLS for port 587 or others
            with smtplib.SMTP(smtp_server, port) as server:
                server.starttls(context=context)
                server.login(smtp_username, smtp_password)
                server.send_message(msg)
        
        return True, f"Email with {len(wo_numbers)} job cards sent successfully to {recipient_email}"
        
    except smtplib.SMTPAuthenticationError:
        return False, "Email authentication failed. Please check your SMTP credentials."
    except smtplib.SMTPException:
        return False, "Failed to send email. Please check your SMTP configuration."
    except Exception:
        return False, "An error occurred while sending the email. Please try again."


def is_email_configured() -> bool:
    """Check if email configuration is available"""
    smtp_server = os.getenv('SMTP_SERVER')
    smtp_username = os.getenv('SMTP_USERNAME')
    smtp_password = os.getenv('SMTP_PASSWORD')
    
    return all([smtp_server, smtp_username, smtp_password])
