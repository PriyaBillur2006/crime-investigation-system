from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app
from app.db import get_db_connection, get_cursor
from app.utils.decorators import login_required, role_required
from app.utils.helpers import allowed_file
from werkzeug.utils import secure_filename
import os
from app.utils.intelligence import calculate_suspicion_score
from app.utils.duplicate_detection import detect_duplicate_complaints, check_exact_duplicate
from app.utils.pdf_utils import generate_fir_pdf, get_fir_filename

public_bp = Blueprint('public', __name__)

@public_bp.route('/dashboard')
@login_required
@role_required('public')
def public_dashboard():
    conn = get_db_connection()
    cursor = get_cursor(conn)
    cursor.execute('SELECT c.*, cat.name as category_name FROM complaints c JOIN categories cat ON c.category_id = cat.id WHERE c.user_id = %s ORDER BY c.created_at DESC', (session['user_id'],))
    my_complaints = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('public_dashboard.html', my_complaints=my_complaints)

@public_bp.route('/file_complaint', methods=['GET', 'POST'])
@login_required
@role_required('public')
def file_complaint():
    conn = get_db_connection()
    cursor = get_cursor(conn)
    
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        location = request.form['location']
        lat = request.form.get('lat')
        lng = request.form.get('lng')
        category_id = request.form['category_id']
        priority = request.form.get('priority', 'Low')
        
        # Handle file upload
        filename = None
        if 'evidence_image' in request.files:
            file = request.files['evidence_image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))

        # Calculate suspicion score
        fake_score = calculate_suspicion_score(title, description, location, user_id=session.get('user_id'), has_image=bool(filename))

        conn = get_db_connection()
        cursor = get_cursor(conn, dictionary=False)
        
        # Check for exact duplicates to prevent double submit
        exact_duplicate = check_exact_duplicate(title, location, session['user_id'], time_window_minutes=30)
        if exact_duplicate:
            flash('This incident has already been reported by you recently. Please check your complaints.', 'warning')
            cursor.close()
            conn.close()
            return redirect(url_for('public.public_dashboard'))

        # Check for similar complaints (potential duplicates)
        similar_complaints = detect_duplicate_complaints(title, description, location, category_id, threshold=0.75)
        
        if similar_complaints:
            # Store complaint data in session for review
            session['pending_complaint'] = {
                'title': title,
                'description': description,
                'location': location,
                'lat': lat,
                'lng': lng,
                'category_id': category_id,
                'priority': priority,
                'filename': filename,
                'fake_score': fake_score
            }
            
            # Show duplicate warning to user
            flash(f'Found {len(similar_complaints)} similar complaint(s). Please review before confirming.', 'warning')
            return redirect(url_for('public.review_duplicates', similar_count=len(similar_complaints)))

        # No duplicates found, proceed with complaint filing
        cursor.execute('INSERT INTO complaints (user_id, title, description, location, lat, lng, category_id, priority_level, evidence_image) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)', 
                       (session['user_id'], title, description, location, lat, lng, category_id, priority, filename))
        conn.commit()
        complaint_id = cursor.lastrowid
        
        flash('Complaint filed successfully.', 'success')
        cursor.close()
        conn.close()
        return redirect(url_for('public.public_dashboard'))
        
    cursor.execute('SELECT * FROM categories')
    categories = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('public_file_complaint.html', categories=categories)

@public_bp.route('/review_duplicates')
@login_required
@role_required('public')
def review_duplicates():
    """Review similar complaints before filing"""
    if 'pending_complaint' not in session:
        return redirect(url_for('public.file_complaint'))
    
    similar_count = request.args.get('similar_count', 0, type=int)
    pending = session['pending_complaint']
    
    conn = get_db_connection()
    cursor = get_cursor(conn)
    
    # Get similar complaints for display
    similar_complaints = detect_duplicate_complaints(
        pending['title'],
        pending['description'],
        pending['location'],
        pending['category_id'],
        threshold=0.75
    )
    
    cursor.close()
    conn.close()
    
    return render_template('review_duplicates.html', 
                          similar_complaints=similar_complaints,
                          pending_complaint=pending)

@public_bp.route('/confirm_complaint', methods=['POST'])
@login_required
@role_required('public')
def confirm_complaint():
    """Confirm filing complaint after reviewing duplicates"""
    if 'pending_complaint' not in session:
        flash('No pending complaint to file', 'danger')
        return redirect(url_for('public.file_complaint'))
    
    pending = session['pending_complaint']
    
    conn = get_db_connection()
    cursor = get_cursor(conn, dictionary=False)
    
    try:
        cursor.execute('INSERT INTO complaints (user_id, title, description, location, lat, lng, category_id, priority_level, evidence_image) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)', 
                       (session['user_id'], pending['title'], pending['description'], pending['location'], 
                        pending['lat'], pending['lng'], pending['category_id'], pending['priority'], pending['filename']))
        conn.commit()
        
        del session['pending_complaint']
        flash('Complaint filed successfully.', 'success')
    except Exception as e:
        conn.rollback()
        flash(f'Error filing complaint: {str(e)}', 'danger')
    finally:
        cursor.close()
        conn.close()
    
    return redirect(url_for('public.public_dashboard'))

@public_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@role_required('public')
def public_profile():
    conn = get_db_connection()
    cursor = get_cursor(conn)
    
    if request.method == 'POST':
        full_name = request.form['full_name']
        email = request.form['email']
        phone = request.form['phone']
        location = request.form['location']
        cursor.execute('UPDATE users SET full_name=%s, email=%s, phone=%s, location=%s WHERE id=%s', 
                       (full_name, email, phone, location, session['user_id']))
        conn.commit()
        flash('Profile updated successfully', 'success')
        
    cursor.execute('SELECT * FROM users WHERE id = %s', (session['user_id'],))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template('public_profile.html', user=user)

@public_bp.route('/case_details/<int:complaint_id>')
@login_required
def case_details(complaint_id):
    conn = get_db_connection()
    cursor = get_cursor(conn)
    
    cursor.execute('SELECT c.*, cat.name as category_name FROM complaints c JOIN categories cat ON c.category_id = cat.id WHERE c.id = %s', (complaint_id,))
    complaint = cursor.fetchone()
    
    if not complaint:
        cursor.close()
        conn.close()
        flash('Complaint not found', 'danger')
        return redirect(url_for('public.public_dashboard'))
    
    if session.get('role') in ['police', 'admin', 'authority']:
        cursor.execute('SELECT cu.*, u.full_name as officer_name FROM case_updates cu JOIN users u ON cu.updated_by = u.id WHERE cu.complaint_id = %s ORDER BY cu.created_at DESC', (complaint_id,))
    else:
        cursor.execute('SELECT cu.*, u.full_name as officer_name FROM case_updates cu JOIN users u ON cu.updated_by = u.id WHERE cu.complaint_id = %s AND cu.is_internal = 0 ORDER BY cu.created_at DESC', (complaint_id,))
    updates = cursor.fetchall()
    
    # Fetch potential duplicates (Related Intelligence)
    cursor.execute('''
        SELECT id, title FROM complaints 
        WHERE (title LIKE %s OR location = %s) 
        AND id != %s 
        LIMIT 3
    ''', (f"%{complaint['title'][:10]}%", complaint['location'], complaint_id))
    related_cases = cursor.fetchall()
    
    # Fetch Toolkit Data
    cursor.execute('SELECT * FROM case_checklist WHERE complaint_id = %s', (complaint_id,))
    checklist = cursor.fetchall()
    
    cursor.execute('SELECT s.* FROM suspects s JOIN case_suspects cs ON s.id = cs.suspect_id WHERE cs.complaint_id = %s', (complaint_id,))
    linked_suspects = cursor.fetchall()
    
    # Get all suspects for the 'Link' dropdown
    cursor.execute('SELECT id, name, alias FROM suspects')
    all_suspects = cursor.fetchall()
    
    # Check if an FIR exists for this complaint
    cursor.execute('SELECT * FROM firs WHERE complaint_id = %s', (complaint_id,))
    fir = cursor.fetchone()
    
    cursor.close()
    conn.close()
    return render_template('case_details.html', 
                          complaint=complaint, 
                          updates=updates, 
                          related_cases=related_cases,
                          fir=fir,
                          checklist=checklist,
                          linked_suspects=linked_suspects,
                          all_suspects=all_suspects)

@public_bp.route('/quick_report', methods=['GET', 'POST'])
def quick_report():
    
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        location = request.form['location']
        lat = request.form.get('lat')
        lng = request.form.get('lng')
        category_id = request.form['category_id']
        incident_time = request.form['incident_time']
        
        filename = None
        if 'evidence_image' in request.files:
            file = request.files['evidence_image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
        
        # Calculate suspicion score for anonymous report
        fake_score = calculate_suspicion_score(title, description, location, has_image=bool(filename))

        conn = get_db_connection()
        cursor = get_cursor(conn, dictionary=False)
        cursor.execute('INSERT INTO complaints (user_id, title, description, location, lat, lng, category_id, incident_time, evidence_image, fake_score) VALUES (NULL, %s, %s, %s, %s, %s, %s, %s, %s, %s)', 
                       (title, description, location, lat, lng, category_id, incident_time, filename, fake_score))
        conn.commit()
        flash('Anonymous Report transmitted successfully!', 'success')
        return redirect(url_for('auth.index'))
        
    conn = get_db_connection()
    cursor = get_cursor(conn)
    cursor.execute('SELECT * FROM categories')
    categories = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('quick_report.html', categories=categories)

@public_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        flash('Thank you for contacting us. We will get back to you soon!', 'success')
        return redirect(url_for('public.contact'))
    return render_template('contact.html')

@public_bp.route('/search')
@login_required
def search():
    query = request.args.get('q')
    conn = get_db_connection()
    cursor = get_cursor(conn)
    
    if session.get('role') in ['police', 'admin', 'authority']:
        search_query = "SELECT c.*, cat.name as category_name, u.full_name as reporter FROM complaints c JOIN categories cat ON c.category_id = cat.id LEFT JOIN users u ON c.user_id = u.id WHERE c.title LIKE %s OR c.location LIKE %s"
        cursor.execute(search_query, (f'%{query}%', f'%{query}%'))
    else:
        # Citizens can only search their own cases
        search_query = "SELECT c.*, cat.name as category_name, u.full_name as reporter FROM complaints c JOIN categories cat ON c.category_id = cat.id LEFT JOIN users u ON c.user_id = u.id WHERE (c.title LIKE %s OR c.location LIKE %s) AND c.user_id = %s"
        cursor.execute(search_query, (f'%{query}%', f'%{query}%', session['user_id']))
        
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('search_results.html', query=query, results=results)


