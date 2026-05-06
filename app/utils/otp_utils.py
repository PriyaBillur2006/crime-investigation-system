import random
import string
from datetime import datetime, timedelta
from app.db import get_db_connection, get_cursor

# Store OTP in memory with timestamp (in production, use database)
otp_store = {}

def generate_otp(length=6):
    """Generate a random OTP of specified length"""
    return ''.join(random.choices(string.digits, k=length))

def send_otp_to_email(email, otp):
    """
    Send OTP to user email
    For production, integrate with email service like SendGrid, AWS SES, or SMTP
    """
    try:
        # Placeholder for email sending logic
        # In production, use proper email service
        print(f"OTP for {email}: {otp}")
        return True
    except Exception as e:
        print(f"Error sending OTP: {str(e)}")
        return False

def store_otp(username, otp, expiry_minutes=5):
    """Store OTP with expiry time"""
    expiry_time = datetime.now() + timedelta(minutes=expiry_minutes)
    otp_store[username] = {
        'otp': otp,
        'expiry': expiry_time,
        'attempts': 0
    }
    return True

def verify_otp(username, entered_otp, max_attempts=3):
    """
    Verify OTP for user
    Returns: (status, message)
    """
    if username not in otp_store:
        return False, "OTP not found. Please request a new OTP."
    
    otp_data = otp_store[username]
    
    # Check expiry
    if datetime.now() > otp_data['expiry']:
        del otp_store[username]
        return False, "OTP has expired. Please request a new OTP."
    
    # Check attempts
    if otp_data['attempts'] >= max_attempts:
        del otp_store[username]
        return False, "Maximum OTP attempts exceeded. Please request a new OTP."
    
    # Verify OTP
    if otp_data['otp'] == entered_otp:
        del otp_store[username]
        return True, "OTP verified successfully."
    else:
        otp_data['attempts'] += 1
        remaining = max_attempts - otp_data['attempts']
        return False, f"Invalid OTP. {remaining} attempts remaining."

def get_otp_expiry_time(username):
    """Get remaining time for OTP expiry"""
    if username not in otp_store:
        return None
    
    otp_data = otp_store[username]
    remaining = otp_data['expiry'] - datetime.now()
    
    if remaining.total_seconds() <= 0:
        del otp_store[username]
        return None
    
    return int(remaining.total_seconds())

def clear_expired_otps():
    """Clear all expired OTPs from store"""
    expired = []
    for username, data in otp_store.items():
        if datetime.now() > data['expiry']:
            expired.append(username)
    
    for username in expired:
        del otp_store[username]
    
    return len(expired)

def send_otp_sms(phone, otp):
    """
    Send OTP via SMS
    For production, integrate with Twilio, AWS SNS, or similar service
    """
    try:
        # Placeholder for SMS sending logic
        # from twilio.rest import Client
        # client = Client(account_sid, auth_token)
        # message = client.messages.create(
        #     body=f"Your OTP is: {otp}",
        #     from_="+1234567890",
        #     to=phone
        # )
        print(f"SMS OTP for {phone}: {otp}")
        return True
    except Exception as e:
        print(f"Error sending SMS: {str(e)}")
        return False
