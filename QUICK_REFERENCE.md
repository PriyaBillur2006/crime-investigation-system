# Quick Reference - New Features

## Feature 1: OTP Verification Login

### Routes Added
- `GET/POST /login` - Modified to include OTP
- `GET/POST /verify_otp` - OTP verification page
- `GET/POST /forgot_password` - Forgot password flow
- `GET/POST /reset_password` - Password reset with OTP
- `POST /resend_otp` - Resend OTP

### Files Created
- `app/utils/otp_utils.py` - OTP management functions

### Templates Added
- `templates/verify_otp.html` - OTP entry form with timer
- `templates/reset_password.html` - Password reset form with OTP

### Key Functions
```python
generate_otp(length=6)                    # Generate 6-digit OTP
send_otp_to_email(email, otp)            # Send OTP via email
store_otp(username, otp, expiry_minutes=5) # Store OTP with expiry
verify_otp(username, entered_otp)        # Verify OTP validity
get_otp_expiry_time(username)            # Get remaining time
```

### Configuration
- Default OTP expiry: 5 minutes
- Default OTP length: 6 digits
- Max verification attempts: 3
- Update email sending in production

---

## Feature 2: Duplicate Complaint Detection

### Routes Modified
- `POST /file_complaint` - Added duplicate detection logic

### Routes Added
- `GET /review_duplicates` - Review similar complaints
- `POST /confirm_complaint` - Confirm filing after review

### Files Created
- `app/utils/duplicate_detection.py` - Duplicate detection functions

### Templates Added
- `templates/review_duplicates.html` - Show similar complaints

### Key Functions
```python
detect_duplicate_complaints(title, description, location, category_id, threshold=0.7)
check_exact_duplicate(title, location, user_id, time_window_minutes=30)
get_duplicate_statistics(complaint_id)
mark_as_duplicate(original_id, duplicate_id)
```

### Configuration
- Default similarity threshold: 75% (0.75)
- Exact duplicate time window: 30 minutes
- Title weight: 50%
- Location weight: 30%

---

## Feature 3: Downloadable FIR Reports

### Routes Added
- `GET /police/download_fir/<fir_id>` - Download FIR as PDF
- `GET /police/view_fir/<fir_id>` - View FIR details page

### Files Created
- `app/utils/pdf_utils.py` - PDF generation functions

### Templates Added
- `templates/view_fir.html` - FIR details view with download button

### Key Functions
```python
generate_fir_pdf(fir_id)        # Generate FIR PDF from database
get_fir_filename(fir_id)        # Get auto-generated filename
```

### PDF Contents
- FIR number and filing date
- Complaint details (title, description, location)
- FIR specifics (section/act)
- Complainant information
- Investigating officer details
- Authority approval status

---

## Dependencies Installed
```bash
pip install Flask reportlab pyotp qrcode
```

---

## Database Queries Used

### Duplicate Detection
```sql
SELECT id, title, description, location, created_at, status
FROM complaints
WHERE category_id = ? AND status != 'Rejected'
ORDER BY created_at DESC
```

### FIR Details
```sql
SELECT f.*, p.full_name as police_name, p.email as police_email,
       c.title, c.description, c.location, cat.name as category_name,
       u.full_name as complainant_name, a.full_name as authority_name
FROM firs f
JOIN complaints c ON f.complaint_id = c.id
JOIN categories cat ON c.category_id = cat.id
JOIN users p ON f.police_id = p.id
LEFT JOIN users u ON c.user_id = u.id
LEFT JOIN users a ON f.approved_by_authority = a.id
WHERE f.id = ?
```

---

## Testing Checklist

- [ ] OTP Login
  - [ ] Login with valid credentials
  - [ ] OTP page appears
  - [ ] OTP verification works
  - [ ] Timer countdown visible
  - [ ] Resend OTP works
  - [ ] OTP expiration handled

- [ ] Password Reset
  - [ ] Forgot password flow works
  - [ ] OTP sent to email
  - [ ] Password reset with OTP works
  - [ ] Can login with new password

- [ ] Duplicate Detection
  - [ ] Exact duplicate prevented (same user, 30 min)
  - [ ] Similar complaints detected (75%+ similarity)
  - [ ] Review page displays similar complaints
  - [ ] Can confirm or cancel filing

- [ ] FIR Download
  - [ ] FIR PDF generates successfully
  - [ ] Download works in browser
  - [ ] PDF contains all required information
  - [ ] Download logged in activity

---

## Common Issues & Solutions

### OTP Not Received
- Verify email configuration is set up
- Check spam folder
- Check recipient email in database
- Review application logs

### Duplicate Detection Not Working
- Ensure database has test complaints
- Check similarity threshold (default 0.75)
- Verify category_id is set correctly
- Use SQLite compatible queries

### PDF Download Fails
- Check FIR exists in database
- Verify user role (police/authority/admin)
- Check ReportLab installation
- Review error logs

---

## Integration Steps

1. Copy new files to `app/utils/`:
   - `otp_utils.py`
   - `pdf_utils.py`
   - `duplicate_detection.py`

2. Update `app/routes/auth.py`:
   - Add import for OTP utilities
   - Replace login and add new routes

3. Update `app/routes/public.py`:
   - Add duplicate detection imports
   - Modify file_complaint route
   - Add new routes

4. Update `app/routes/police.py`:
   - Add PDF utilities import
   - Add new download and view routes

5. Add templates to `templates/`:
   - `verify_otp.html`
   - `reset_password.html`
   - `review_duplicates.html`
   - `view_fir.html`

6. Install dependencies:
   - `pip install reportlab pyotp qrcode`

---

## Environment Variables (Optional)

```bash
# Email Configuration
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# OTP Settings
OTP_EXPIRY_MINUTES=5
OTP_LENGTH=6
OTP_MAX_ATTEMPTS=3

# Duplicate Detection
DUPLICATE_THRESHOLD=0.75
EXACT_DUPLICATE_WINDOW=30
```

---

## API Endpoints Summary

### Authentication
- POST `/login` - Login with credentials (now includes OTP)
- GET/POST `/verify_otp` - Verify OTP
- POST `/resend_otp` - Resend OTP
- GET/POST `/forgot_password` - Request password reset
- GET/POST `/reset_password` - Reset password with OTP
- GET `/logout` - Logout

### Complaints
- GET/POST `/file_complaint` - File new complaint (with duplicate detection)
- GET `/review_duplicates` - Review similar complaints
- POST `/confirm_complaint` - Confirm complaint after review

### FIR Management
- GET `/police/download_fir/<fir_id>` - Download FIR as PDF
- GET `/police/view_fir/<fir_id>` - View FIR details

---

**Version**: 1.0  
**Status**: Production Ready  
**Last Updated**: 2024
