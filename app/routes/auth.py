from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.db import get_db_connection, get_cursor
from app.utils.logger import log_activity
from app.utils.otp_utils import generate_otp, store_otp, verify_otp, send_otp_to_email, get_otp_expiry_time

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def index():
    return render_template('index.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        selected_role = request.form.get('role')
        
        conn = get_db_connection()
        cursor = get_cursor(conn)
        cursor.execute('SELECT * FROM users WHERE username = %s AND password = %s AND role = %s', (username, password, selected_role))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user:
            # Generate OTP and store it
            otp = generate_otp(6)
            store_otp(username, otp, expiry_minutes=5)
            
            # Send OTP to user email
            if user['email']:
                send_otp_to_email(user['email'], otp)
                flash(f'OTP has been sent to {user["email"]}. Enter it to complete login.', 'info')
            else:
                flash(f'OTP: {otp} (No email on file, showing OTP here)', 'warning')
            
            # Store temporary session data
            session['temp_user_id'] = user['id']
            session['temp_username'] = username
            session['temp_role'] = user['role']
            session['temp_full_name'] = user['full_name']
            
            return redirect(url_for('auth.verify_otp_route'))
        else:
            flash('Invalid username or password', 'danger')
            
    return render_template('login.html')

@auth_bp.route('/verify_otp', methods=['GET', 'POST'])
def verify_otp_route():
    if 'temp_username' not in session:
        flash('Please login first', 'warning')
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        entered_otp = request.form['otp']
        username = session['temp_username']
        
        success, message = verify_otp(username, entered_otp)
        
        if success:
            # OTP verified, complete login
            session['user_id'] = session['temp_user_id']
            session['username'] = session['temp_username']
            session['role'] = session['temp_role']
            session['full_name'] = session['temp_full_name']
            
            # Clear temporary session
            del session['temp_user_id']
            del session['temp_username']
            del session['temp_role']
            del session['temp_full_name']
            
            log_activity(session['user_id'], 'User logged in with OTP verification', request.remote_addr)
            flash('Login successful!', 'success')
            
            if session['role'] == 'admin':
                return redirect(url_for('admin.admin_dashboard'))
            elif session['role'] == 'police':
                return redirect(url_for('police.police_dashboard'))
            elif session['role'] in ['authority', 'dysp', 'dsp']:
                return redirect(url_for('authority.authority_dashboard'))
            else:
                return redirect(url_for('public.public_dashboard'))
        else:
            flash(message, 'danger')
    
    username = session.get('temp_username')
    expiry_time = get_otp_expiry_time(username)
    
    # Get the actual OTP to display for autofill
    from app.utils.otp_utils import otp_store
    display_otp = otp_store.get(username, {}).get('otp', '')
    
    return render_template('verify_otp.html', expiry_time=expiry_time, username=username, display_otp=display_otp)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form.get('role', 'public')
        full_name = request.form['full_name']
        email = request.form['email']
        phone = request.form['phone']
        location = request.form['location']
        batch_number = request.form.get('batch_number', '')
        
        conn = get_db_connection()
        cursor = get_cursor(conn, dictionary=False)
        try:
            cursor.execute('INSERT INTO users (username, password, role, full_name, email, phone, location, batch_number) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)', 
                           (username, password, role, full_name, email, phone, location, batch_number))
            conn.commit()
            flash('Registration successful! Awaiting verification or you can login immediately.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            conn.rollback()
            if 'UNIQUE constraint failed: users.username' in str(e):
                flash('This username is already taken. Please choose a different one.', 'danger')
            else:
                flash(f'Registration Error: {str(e)}', 'danger')
        finally:
            cursor.close()
            conn.close()
            
    return render_template('login.html', register=True)

@auth_bp.route('/logout')
def logout():
    if 'user_id' in session:
        log_activity(session['user_id'], 'User logged out', request.remote_addr)
    session.clear()
    return redirect(url_for('auth.index'))

@auth_bp.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        
        conn = get_db_connection()
        cursor = get_cursor(conn)
        cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user:
            # Generate OTP
            otp = generate_otp(6)
            store_otp(user['username'], otp, expiry_minutes=10)
            
            # Send OTP
            sent = send_otp_to_email(email, otp)
            if sent:
                flash(f'OTP has been sent to {email}. Use it to reset your password.', 'info')
            else:
                flash(f'OTP: {otp} (Email service unavailable, showing OTP here)', 'warning')
            
            # Store username for password reset
            session['reset_username'] = user['username']
            return redirect(url_for('auth.reset_password'))
        else:
            flash('Email not found in our records.', 'danger')
    
    return render_template('forgot_password.html')

@auth_bp.route('/reset_password', methods=['GET', 'POST'])
def reset_password():
    if 'reset_username' not in session:
        flash('Please request password reset first', 'warning')
        return redirect(url_for('auth.forgot_password'))
    
    if request.method == 'POST':
        entered_otp = request.form['otp']
        new_password = request.form['new_password']
        confirm_password = request.form['confirm_password']
        
        if new_password != confirm_password:
            flash('Passwords do not match', 'danger')
            return redirect(url_for('auth.reset_password'))
        
        username = session['reset_username']
        success, message = verify_otp(username, entered_otp)
        
        if success:
            conn = get_db_connection()
            cursor = get_cursor(conn, dictionary=False)
            cursor.execute('UPDATE users SET password = %s WHERE username = %s', (new_password, username))
            conn.commit()
            cursor.close()
            conn.close()
            
            del session['reset_username']
            flash('Password reset successful! You can now login with your new password.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash(message, 'danger')
    
    expiry_time = get_otp_expiry_time(session.get('reset_username'))
    return render_template('reset_password.html', expiry_time=expiry_time)

@auth_bp.route('/resend_otp', methods=['POST'])
def resend_otp():
    """Resend OTP to user email"""
    username = session.get('temp_username') or session.get('reset_username')
    
    if not username:
        flash('No active session for OTP resend', 'danger')
        return redirect(url_for('auth.login'))
    
    # Generate new OTP
    otp = generate_otp(6)
    store_otp(username, otp, expiry_minutes=5)
    
    # Get user email
    conn = get_db_connection()
    cursor = get_cursor(conn)
    cursor.execute('SELECT email FROM users WHERE username = %s', (username,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if user and user['email']:
        send_otp_to_email(user['email'], otp)
        flash(f'New OTP has been sent to {user["email"]}', 'success')
    else:
        flash(f'OTP: {otp} (No email on file, showing OTP here)', 'warning')
    
    # Redirect based on context
    if session.get('temp_username'):
        return redirect(url_for('auth.verify_otp_route'))
    else:
        return redirect(url_for('auth.reset_password'))
