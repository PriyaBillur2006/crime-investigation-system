# Crime Investigation System - New Features Documentation

## Overview
This document describes the three new features added to the Crime Investigation System:
1. **OTP Verification for Login** - Two-factor authentication for secure login
2. **Duplicate Complaint Detection** - Intelligent system to identify and alert about similar complaints
3. **Downloadable FIR Reports** - Generate and download FIR reports as PDF

---

## 1. OTP Verification for Login

### Description
OTP (One-Time Password) verification adds an extra layer of security to user login. After entering correct credentials, users receive a one-time code via email and must enter it to complete login.

### Features
- **OTP Generation**: Secure 6-digit OTP generated for each login attempt
- **Email Delivery**: OTP sent to registered email address
- **Time-based Expiry**: OTP expires after 5 minutes by default
- **Retry Limit**: Maximum 3 attempts to enter correct OTP
- **Resend Functionality**: Users can request new OTP if not received
- **Auto-expiry Display**: Real-time countdown timer on verification page

### User Flow

#### Login with OTP:
1. User navigates to login page
2. Enters username, password, and selects role
3. Clicks "Login"
4. System validates credentials
5. If valid, generates OTP and sends to user's email
6. User is redirected to OTP verification page
7. User enters 6-digit OTP received in email
8. System verifies OTP
9. If correct, user is logged in
10. If incorrect, user gets feedback with remaining attempts

#### Password Reset with OTP:
1. User clicks "Forgot Password" on login page
2. Enters email address
3. System sends OTP to email
4. User enters OTP
5. User sets new password
6. System updates password in database
7. User can now login with new password

### Implementation Details

**File: `app/utils/otp_utils.py`**
- `generate_otp(length=6)`: Generates random OTP
- `send_otp_to_email(email, otp)`: Sends OTP via email (placeholder for production)
- `store_otp(username, otp, expiry_minutes=5)`: Stores OTP with expiry
- `verify_otp(username, entered_otp, max_attempts=3)`: Verifies entered OTP
- `get_otp_expiry_time(username)`: Returns remaining time for OTP
- `send_otp_sms(phone, otp)`: Sends OTP via SMS (placeholder for production)

**File: `app/routes/auth.py` - New Routes:**
- `/login` - Modified to generate and send OTP after credential validation
- `/verify_otp` [GET/POST] - OTP verification page
- `/forgot_password` [GET/POST] - Password reset request
- `/reset_password` [GET/POST] - Password reset with OTP verification
- `/resend_otp` [POST] - Resend OTP to user

**Templates:**
- `templates/verify_otp.html` - OTP verification form with countdown timer
- `templates/reset_password.html` - Password reset form with OTP

### Configuration

To enable email sending in production, update the `send_otp_to_email()` function in `app/utils/otp_utils.py`:

```python
# Option 1: Using Flask-Mail
from flask_mail import Mail, Message
mail = Mail(app)

def send_otp_to_email(email, otp):
    msg = Message('Your OTP', recipients=[email])
    msg.body = f'Your OTP is: {otp}'
    mail.send(msg)

# Option 2: Using SMTP
import smtplib
from email.mime.text import MIMEText

def send_otp_to_email(email, otp):
    sender = 'your-email@gmail.com'
    password = 'your-app-password'
    
    msg = MIMEText(f'Your OTP is: {otp}')
    msg['Subject'] = 'Crime Investigation System - OTP Verification'
    
    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login(sender, password)
        server.sendmail(sender, email, msg.as_string())
```

---

## 2. Duplicate Complaint Detection

### Description
This feature intelligently detects similar complaints filed by users or others, helping to prevent duplicate investigations and track patterns in reported crimes.

### Features
- **Similarity Analysis**: Compares new complaints with existing ones based on:
  - Title matching
  - Location matching
  - Category similarity
- **Configurable Threshold**: Adjustable similarity threshold (default: 0.75 or 75%)
- **Weighted Scoring**: Title and location weighted more heavily than description
- **User Review**: Before filing, users review similar complaints
- **Exact Duplicate Prevention**: Blocks identical complaints from same user within 30 minutes
- **Pattern Analysis**: Helps authorities identify crime hotspots and trends

### Features Implemented

1. **Exact Duplicate Check**:
   - Prevents duplicate submission by same user within time window
   - Default window: 30 minutes
   - Checks: exact title and location match

2. **Similar Complaint Detection**:
   - Uses sequence matching algorithm
   - Calculates similarity score (0-100%)
   - Default threshold: 75% similarity
   - Compares title (50% weight) and location (30% weight)

3. **User Review Process**:
   - User sees list of similar complaints before confirmation
   - Can review details of each similar complaint
   - Can choose to confirm or cancel filing

### User Flow

1. User files new complaint with title, description, location, category
2. System checks for exact duplicates (same user, same location, within 30 min)
3. If exact duplicate found:
   - Show warning message
   - Redirect to dashboard
4. If no exact duplicate:
   - Check for similar complaints (75% match or higher)
5. If similar complaints found:
   - Display review page with list of similar complaints
   - Show similarity percentages
   - Allow user to confirm or cancel
6. If user confirms:
   - File new complaint
   - Redirect to dashboard
7. If no similar complaints found:
   - File complaint immediately

### Implementation Details

**File: `app/utils/duplicate_detection.py`**
- `similarity_ratio(a, b)`: Calculates string similarity ratio
- `detect_duplicate_complaints(title, description, location, category_id, threshold=0.7)`: Finds similar complaints
- `check_exact_duplicate(title, location, user_id, time_window_minutes=30)`: Checks for exact duplicates
- `get_duplicate_statistics(complaint_id)`: Gets duplicate analysis for a complaint
- `mark_as_duplicate(original_complaint_id, duplicate_complaint_id)`: Links duplicate complaints

**File: `app/routes/public.py` - Modified Routes:**
- `/file_complaint` [GET/POST] - Added duplicate detection logic
- `/review_duplicates` [GET] - New route to review similar complaints
- `/confirm_complaint` [POST] - New route to confirm complaint filing

**Templates:**
- `templates/review_duplicates.html` - Shows similar complaints with comparison

### Configuration

Adjust similarity threshold in `app/routes/public.py`:

```python
# Current threshold (75% similarity)
similar_complaints = detect_duplicate_complaints(title, description, location, category_id, threshold=0.75)

# Adjust to be more strict (require 85% match):
similar_complaints = detect_duplicate_complaints(title, description, location, category_id, threshold=0.85)

# Adjust to be more lenient (accept 60% match):
similar_complaints = detect_duplicate_complaints(title, description, location, category_id, threshold=0.60)
```

---

## 3. Downloadable FIR Reports

### Description
Generates and allows download of FIR (First Information Report) documents as PDF files. These reports contain all relevant case information and can be printed or archived.

### Features
- **PDF Generation**: Creates professional FIR PDF documents using ReportLab
- **Comprehensive Details**: Includes:
  - FIR number and filing date
  - Complaint information (title, description, location, category)
  - FIR specifics (section/act, description)
  - Complainant information
  - Investigating officer details
  - Authority approval status (if approved)
- **Formatted Layout**: Professional document layout with tables and styles
- **File Naming**: Auto-generated filenames include FIR ID and timestamp
- **Access Control**: Only authorized personnel (police, authority, admin) can access
- **Activity Logging**: Download activity is logged for audit trail

### Features Implemented

1. **PDF Generation**:
   - Professional document layout
   - Multiple sections with clear formatting
   - Color-coded headers
   - Bordered tables for data presentation
   - Footer with generation timestamp

2. **Download Endpoint**:
   - Secure download for authorized users
   - Automatic filename generation
   - Proper MIME type headers
   - Activity logging

3. **FIR View Page**:
   - Display FIR details
   - Quick PDF download button
   - Link to complete case details
   - User-friendly formatting

### User Flow

1. Police officer or authority user views FIR details
2. Clicks "Download PDF" button
3. System generates PDF with all FIR information
4. Browser downloads PDF file
5. Download activity is logged in audit trail

### Implementation Details

**File: `app/utils/pdf_utils.py`**
- `generate_fir_pdf(fir_id)`: Generates FIR PDF from database
- `get_fir_filename(fir_id)`: Generates filename for PDF

**File: `app/routes/police.py` - New Routes:**
- `/download_fir/<int:fir_id>` [GET] - Download FIR as PDF
- `/view_fir/<int:fir_id>` [GET] - View FIR details page

**Templates:**
- `templates/view_fir.html` - FIR details view with download option

### PDF Contents

The generated PDF includes:

1. **Header**
   - "FIRST INFORMATION REPORT (FIR)" title
   - FIR number (FIR-{id})
   - Filing date
   - Status

2. **Complaint Details**
   - Title, Category, Description
   - Location, Incident Time
   - Coordinates (Latitude/Longitude)

3. **FIR Specifics**
   - Applicable Section/Act
   - FIR Description

4. **Complainant Information**
   - Name, Email, Phone
   - Location

5. **Investigating Officer**
   - Name, Email, Phone

6. **Authority Approval** (if approved)
   - Approved by name
   - Approval date/time

7. **Footer**
   - Generation timestamp
   - Document authenticity notice

### Usage Example

```python
from app.utils.pdf_utils import generate_fir_pdf, get_fir_filename
from flask import send_file

# Generate PDF for FIR ID 5
pdf_buffer = generate_fir_pdf(5)

# Get filename
filename = get_fir_filename(5)  # Returns: FIR_5_20240101_120000.pdf

# Send to user
return send_file(
    pdf_buffer,
    mimetype='application/pdf',
    as_attachment=True,
    download_name=filename
)
```

---

## Database Schema Updates

The system uses SQLite database with the following relevant tables:

```sql
-- Users table (already exists)
CREATE TABLE users (
    id INT PRIMARY KEY,
    username VARCHAR UNIQUE,
    email VARCHAR,
    phone VARCHAR,
    role ENUM('admin', 'police', 'public', 'authority'),
    ...
)

-- Complaints table (already exists)
CREATE TABLE complaints (
    id INT PRIMARY KEY,
    user_id INT,
    title VARCHAR,
    description TEXT,
    location VARCHAR,
    category_id INT,
    status ENUM('Pending', 'Investigating', 'Solved', 'Rejected'),
    ...
)

-- FIRs table (already exists)
CREATE TABLE firs (
    id INT PRIMARY KEY,
    complaint_id INT,
    police_id INT,
    description TEXT,
    section_act VARCHAR,
    approved_by_authority INT,
    filed_at TIMESTAMP,
    ...
)

-- Case Updates table (already exists)
CREATE TABLE case_updates (
    id INT PRIMARY KEY,
    complaint_id INT,
    update_text TEXT,
    updated_by INT,
    is_internal BOOLEAN,
    ...
)
```

---

## Installation & Setup

### 1. Install Dependencies
```bash
pip install Flask reportlab pyotp qrcode
```

### 2. Copy Utility Files
- Place `app/utils/otp_utils.py` in project
- Place `app/utils/pdf_utils.py` in project
- Place `app/utils/duplicate_detection.py` in project

### 3. Update Auth Routes
- Replace existing `app/routes/auth.py` with updated version
- Or manually add the new routes

### 4. Update Public Routes
- Update `app/routes/public.py` with duplicate detection logic
- Add new endpoints for review and confirmation

### 5. Update Police Routes
- Update `app/routes/police.py` with FIR download functionality
- Add new endpoints for FIR view and download

### 6. Add Templates
- Add `verify_otp.html` to templates folder
- Add `reset_password.html` to templates folder
- Add `review_duplicates.html` to templates folder
- Add `view_fir.html` to templates folder

### 7. Update Base Template (if needed)
Ensure templates can access `get_flashed_messages()` - usually available by default in Flask

---

## Testing the Features

### Test OTP Login:
1. Go to `/login`
2. Enter valid credentials
3. Should redirect to OTP verification page
4. Check console for OTP (or email if configured)
5. Enter OTP and verify login

### Test Duplicate Detection:
1. File a complaint with specific title and location
2. File another complaint with similar title and same/nearby location
3. Should show review duplicates page
4. Review similar complaints and confirm filing

### Test FIR Download:
1. Create FIR as police officer
2. View FIR details
3. Click "Download PDF" button
4. PDF should download with FIR details

---

## Configuration Options

### OTP Settings
- **Expiry**: Default 5 minutes (change in `app/utils/otp_utils.py`)
- **Length**: Default 6 digits (change in `generate_otp(length=6)`)
- **Max Attempts**: Default 3 (change in `verify_otp()`)

### Duplicate Detection Settings
- **Similarity Threshold**: Default 0.75 (75%)
- **Time Window**: Default 30 minutes for exact duplicates
- **Weight Distribution**: Title 50%, Location 30%

### Email Configuration
- Update `send_otp_to_email()` with actual email service
- Options: Flask-Mail, SMTP, SendGrid, AWS SES, etc.

---

## Security Considerations

1. **OTP Storage**: Currently uses in-memory storage (not persisted)
   - For production: Store encrypted OTPs in database with timestamps
   - Add database cleanup for expired OTPs

2. **Rate Limiting**: Consider adding rate limiting to prevent brute force
   - Limit login attempts per IP
   - Limit OTP generation requests

3. **Email Security**: Configure secure email service
   - Use app-specific passwords for SMTP
   - Implement DKIM/SPF for email authentication
   - Use TLS/SSL for email transmission

4. **PDF Generation**: Ensure proper access control
   - Verify user role before generating PDF
   - Log all PDF downloads
   - Consider adding watermarks for confidential documents

---

## Troubleshooting

### Issue: OTP not being sent
**Solution**: 
- Check email configuration
- Verify recipient email address is valid
- Check spam/junk folder
- Review logs for email service errors

### Issue: Duplicate detection not working
**Solution**:
- Verify database has complaints
- Check similarity threshold is not too high
- Ensure category_id is correctly set
- Check database query syntax for SQLite vs MySQL

### Issue: PDF download fails
**Solution**:
- Verify FIR exists in database
- Check user permissions (must be police/authority/admin)
- Check disk space for PDF generation
- Verify ReportLab is installed: `pip show reportlab`

### Issue: Session issues with OTP
**Solution**:
- Ensure session is configured in Flask app
- Check session secret key is set
- Verify temporary session variables are being stored correctly

---

## Future Enhancements

1. **SMS OTP**: Integrate Twilio or AWS SNS for SMS-based OTP
2. **QR Code**: Add QR code to FIR PDFs for quick scanning
3. **Email Verification**: Verify email during registration
4. **Two-factor Authentication**: Make 2FA optional or mandatory
5. **Pattern Analysis**: Create analytics dashboard for duplicate patterns
6. **Auto-clustering**: Automatically group related complaints
7. **Email Receipt**: Send email confirmation after complaint filing
8. **PDF Signing**: Add digital signature to PDF reports
9. **Multi-language Support**: Generate PDFs in multiple languages
10. **API Integration**: Create API endpoints for external systems

---

## Support & Maintenance

For issues or questions:
1. Check logs: `app/utils/logger.py`
2. Review database queries
3. Verify all dependencies are installed
4. Check Flask app configuration
5. Review security settings

---

**Document Version**: 1.0  
**Last Updated**: 2024  
**Maintained By**: Development Team
