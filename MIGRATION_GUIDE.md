# Migration Guide - Adding New Features to Existing Installation

This guide helps you add the new features to an existing Crime Investigation System installation.

---

## Pre-Migration Checklist

- [ ] Backup current database
- [ ] Backup current application files
- [ ] Create git branch for testing
- [ ] Have Python 3.7+ available
- [ ] Have pip/conda available
- [ ] Test environment ready
- [ ] Read FEATURES_DOCUMENTATION.md

---

## Step 1: Install Dependencies

### Command
```bash
cd c:\Users\Pooja\Downloads\crime_investigation_system_full
pip install reportlab pyotp qrcode
```

### Verify Installation
```bash
pip show reportlab
pip show pyotp
pip show qrcode
```

### Expected Output
```
Name: reportlab
Version: 4.0.x

Name: pyotp
Version: 2.x.x

Name: qrcode
Version: 7.x.x
```

---

## Step 2: Add Utility Files

### Copy the following files to `app/utils/`:

1. **otp_utils.py** (NEW)
   - Location: `c:\...\crime_investigation_system_full\app\utils\otp_utils.py`
   - Size: ~150 lines
   - Purpose: OTP management

2. **pdf_utils.py** (NEW)
   - Location: `c:\...\crime_investigation_system_full\app\utils\pdf_utils.py`
   - Size: ~200 lines
   - Purpose: FIR PDF generation

3. **duplicate_detection.py** (NEW)
   - Location: `c:\...\crime_investigation_system_full\app\utils\duplicate_detection.py`
   - Size: ~150 lines
   - Purpose: Duplicate complaint detection

### Verification
```bash
# Check if files exist
ls app/utils/otp_utils.py
ls app/utils/pdf_utils.py
ls app/utils/duplicate_detection.py
```

---

## Step 3: Update Route Files

### 3.1 Update `app/routes/auth.py`

**Changes to Make:**
1. Add imports at the top:
```python
from app.utils.otp_utils import generate_otp, store_otp, verify_otp, send_otp_to_email, get_otp_expiry_time
```

2. Modify existing `login()` function to include OTP step

3. Add new routes:
   - `@auth_bp.route('/verify_otp', methods=['GET', 'POST'])`
   - `@auth_bp.route('/reset_password', methods=['GET', 'POST'])`
   - `@auth_bp.route('/resend_otp', methods=['POST'])`

4. Modify `forgot_password()` function

**Time to Update**: 15-20 minutes

### 3.2 Update `app/routes/public.py`

**Changes to Make:**
1. Add imports:
```python
from app.utils.duplicate_detection import detect_duplicate_complaints, check_exact_duplicate
from app.utils.pdf_utils import generate_fir_pdf, get_fir_filename
```

2. Modify `file_complaint()` function with duplicate detection logic

3. Add new routes:
   - `@public_bp.route('/review_duplicates')`
   - `@public_bp.route('/confirm_complaint', methods=['POST'])`

**Time to Update**: 15-20 minutes

### 3.3 Update `app/routes/police.py`

**Changes to Make:**
1. Add imports:
```python
from flask import send_file
from app.utils.pdf_utils import generate_fir_pdf, get_fir_filename
```

2. Add new routes:
   - `@police_bp.route('/download_fir/<int:fir_id>')`
   - `@police_bp.route('/view_fir/<int:fir_id>')`

**Time to Update**: 10-15 minutes

---

## Step 4: Add Template Files

### Copy the following files to `templates/`:

1. **verify_otp.html** (NEW)
   - Location: `templates/verify_otp.html`
   - Purpose: OTP verification page

2. **reset_password.html** (NEW)
   - Location: `templates/reset_password.html`
   - Purpose: Password reset with OTP

3. **review_duplicates.html** (NEW)
   - Location: `templates/review_duplicates.html`
   - Purpose: Review similar complaints

4. **view_fir.html** (NEW)
   - Location: `templates/view_fir.html`
   - Purpose: View FIR details with download

### Verification
```bash
# Check if files exist
ls templates/verify_otp.html
ls templates/reset_password.html
ls templates/review_duplicates.html
ls templates/view_fir.html
```

---

## Step 5: Verify Syntax

### Check Python Files
```bash
python -m py_compile app/routes/auth.py
python -m py_compile app/routes/public.py
python -m py_compile app/routes/police.py
python -m py_compile app/utils/otp_utils.py
python -m py_compile app/utils/pdf_utils.py
python -m py_compile app/utils/duplicate_detection.py
```

### Expected Result
No output = No syntax errors ✅

---

## Step 6: Test the Implementation

### 6.1 Start Development Server
```bash
python run.py
```

### 6.2 Test OTP Feature

1. Navigate to `http://localhost:5005/login`
2. Enter valid credentials (username, password, role)
3. Click Login
4. Should redirect to OTP verification page
5. Check console output for OTP (or email if configured)
6. Enter OTP and verify login
7. Check if successfully logged in

### 6.3 Test Duplicate Detection

1. Login as public user
2. Navigate to "File Complaint"
3. Fill complaint details
4. Submit complaint
5. If similar complaints exist, should show review page
6. Review similar complaints
7. Confirm or cancel filing

### 6.4 Test FIR Download

1. Login as police officer
2. Create or view existing FIR
3. Click "Download PDF" button
4. PDF should download to browser's download folder
5. Verify PDF opens and contains FIR details

---

## Step 7: Configuration (Production)

### Email Configuration

Update `app/utils/otp_utils.py` function `send_otp_to_email()`:

```python
# Option 1: Gmail SMTP
import smtplib
from email.mime.text import MIMEText

def send_otp_to_email(email, otp):
    sender = 'your-email@gmail.com'
    password = 'your-app-password'  # Use app-specific password
    
    msg = MIMEText(f'Your OTP is: {otp}')
    msg['Subject'] = 'Crime Investigation System - OTP Verification'
    msg['From'] = sender
    msg['To'] = email
    
    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender, password)
            server.sendmail(sender, email, msg.as_string())
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False
```

### Duplicate Detection Configuration

In `app/routes/public.py`, adjust similarity threshold:
```python
# Strict matching (85%)
similar_complaints = detect_duplicate_complaints(title, description, location, category_id, threshold=0.85)

# Lenient matching (65%)
similar_complaints = detect_duplicate_complaints(title, description, location, category_id, threshold=0.65)
```

---

## Step 8: Rollback Plan

If you need to rollback:

### Option 1: Git Rollback
```bash
git checkout app/routes/auth.py
git checkout app/routes/public.py
git checkout app/routes/police.py
git clean -fd app/utils/
rm templates/verify_otp.html
rm templates/reset_password.html
rm templates/review_duplicates.html
rm templates/view_fir.html
```

### Option 2: Manual Rollback
1. Restore backup of route files
2. Delete new utility files
3. Delete new template files
4. Restart application

---

## Step 9: Post-Migration Tasks

### Database
- No schema changes required
- Existing tables already have necessary columns
- Consider adding indexes for performance

### Logging
- Review activity logs for OTP delivery
- Monitor duplicate detection logging
- Check PDF generation logs

### Documentation
- Update system documentation
- Brief team on new features
- Create user guides

### Testing Checklist
- [ ] OTP login works
- [ ] OTP verification with timer
- [ ] OTP resend functionality
- [ ] Password reset works
- [ ] Duplicate detection displays
- [ ] FIR PDF downloads
- [ ] PDF content is correct
- [ ] Error handling works
- [ ] Session management correct
- [ ] Database queries work

---

## Troubleshooting

### Issue: ModuleNotFoundError: No module named 'reportlab'
**Solution**: Run `pip install reportlab`

### Issue: Import errors in auth.py
**Solution**: Check that otp_utils.py exists in app/utils/ directory

### Issue: Templates not found
**Solution**: Verify all .html files are in templates/ folder

### Issue: OTP not being sent
**Solution**: 
- Configure email in send_otp_to_email()
- Check recipient email is valid
- Check email configuration in environment

### Issue: Duplicate detection not working
**Solution**:
- Verify database has test complaints
- Check similarity threshold isn't too high
- Ensure category_id is set

### Issue: PDF download fails
**Solution**:
- Check FIR exists in database
- Verify user has correct role
- Check ReportLab is installed
- Review error logs

---

## Performance Considerations

### Before Going Live

1. **Test with Sample Data**
   - Create 100+ complaints
   - Test duplicate detection with realistic data
   - Benchmark PDF generation time

2. **Monitor Performance**
   - Check database query times
   - Monitor CPU usage during PDF generation
   - Check memory usage with OTP store

3. **Optimize if Needed**
   - Add database indexes for faster searches
   - Cache duplicate detection results
   - Consider async email delivery

---

## Security Checklist

- [ ] Email credentials secured (not in code)
- [ ] OTP expiry working correctly
- [ ] Attempt limiting working
- [ ] Access control verified
- [ ] SQL injection prevention checked
- [ ] CSRF protection enabled
- [ ] SSL/TLS configured
- [ ] Logging enabled for audit trail

---

## Deployment Timeline

| Step | Duration | Status |
|------|----------|--------|
| Backup | 10 min | ⏱️ |
| Install Dependencies | 5 min | ⏱️ |
| Copy Utility Files | 5 min | ⏱️ |
| Update Route Files | 30 min | ⏱️ |
| Add Templates | 10 min | ⏱️ |
| Verify Syntax | 5 min | ⏱️ |
| Test Features | 30 min | ⏱️ |
| Configuration | 20 min | ⏱️ |
| **Total** | **115 min** | ⏱️ |

---

## Support Resources

### Documentation Files
1. **FEATURES_DOCUMENTATION.md** - Complete feature documentation
2. **QUICK_REFERENCE.md** - Quick reference for developers
3. **IMPLEMENTATION_SUMMARY.md** - What was implemented
4. **This File** - Migration guide

### Help & Support
- Check documentation first
- Review error logs: `check_db.py`, logs, etc.
- Review Flask debug output
- Check terminal output for error messages

---

## Verification Checklist

After migration, verify:

- [ ] Application starts without errors
- [ ] Login page loads
- [ ] OTP page accessible
- [ ] File complaint page loads
- [ ] Duplicate review page works
- [ ] FIR view page works
- [ ] PDF download works
- [ ] All templates render correctly
- [ ] No 404 errors
- [ ] No 500 errors
- [ ] Session management works
- [ ] Database queries execute
- [ ] Email (if configured) sends
- [ ] Files are accessible
- [ ] Permissions are correct

---

## Final Sign-off

**Migration Status**: Ready to Deploy ✅

**Prerequisites Met**:
- [ ] All dependencies installed
- [ ] All files copied
- [ ] All routes updated
- [ ] All templates added
- [ ] Syntax verified
- [ ] Features tested
- [ ] Configuration set

**Sign-off By**: __________________ **Date**: __________

---

**Version**: 1.0  
**Last Updated**: 2024  
**Migration Type**: Feature Addition  
**Difficulty Level**: Medium
