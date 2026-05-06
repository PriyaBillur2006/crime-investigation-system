from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app, send_file
import os
from werkzeug.utils import secure_filename
from app.db import get_db_connection, get_cursor
from app.utils.decorators import login_required, role_required
from app.utils.logger import log_activity
from app.utils.helpers import allowed_file
from app.utils.pdf_utils import generate_fir_pdf, get_fir_filename

police_bp = Blueprint('police', __name__)

@police_bp.route('/dashboard')
@login_required
@role_required('police')
def police_dashboard():
    conn = get_db_connection()
    cursor = get_cursor(conn)
    cursor.execute('SELECT c.*, cat.name as category_name, u.full_name as reporter FROM complaints c JOIN categories cat ON c.category_id = cat.id LEFT JOIN users u ON c.user_id = u.id WHERE c.assigned_officer_id = %s AND (c.status = "Pending" OR c.status = "Investigating")', (session['user_id'],))
    my_cases = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('police_dashboard.html', my_cases=my_cases)

@police_bp.route('/complaints')
@login_required
@role_required(['police', 'admin'])
def view_complaints():
    conn = get_db_connection()
    cursor = get_cursor(conn)
    cursor.execute('SELECT c.*, cat.name as category_name, u.full_name as reporter FROM complaints c JOIN categories cat ON c.category_id = cat.id LEFT JOIN users u ON c.user_id = u.id ORDER BY c.priority_level DESC, c.created_at DESC')
    complaints = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('police_complaints.html', complaints=complaints)

@police_bp.route('/update_status/<int:complaint_id>', methods=['POST'])
@login_required
@role_required('police')
def update_complaint_status(complaint_id):
    status = request.form['status']
    conn = get_db_connection()
    cursor = get_cursor(conn, dictionary=False)
    cursor.execute('UPDATE complaints SET status = %s WHERE id = %s', (status, complaint_id))
    
    update_text = f"Operational Status changed to: {status}"
    cursor.execute('INSERT INTO case_updates (complaint_id, update_text, updated_by) VALUES (%s, %s, %s)', 
                   (complaint_id, update_text, session['user_id']))
    
    conn.commit()
    log_activity(session['user_id'], f'Updated complaint {complaint_id} status to {status}', request.remote_addr)
    cursor.close()
    conn.close()
    flash(f'Status updated to {status} and logged in timeline.', 'success')
    return redirect(url_for('police.police_dashboard'))

@police_bp.route('/create_fir/<int:complaint_id>', methods=['GET', 'POST'])
@login_required
@role_required('police')
def create_fir(complaint_id):
    if request.method == 'POST':
        description = request.form['description']
        section_act = request.form['section_act']
        conn = get_db_connection()
        cursor = get_cursor(conn, dictionary=False)
        cursor.execute('INSERT INTO firs (complaint_id, police_id, description, section_act) VALUES (%s, %s, %s, %s)', (complaint_id, session['user_id'], description, section_act))
        cursor.execute('UPDATE complaints SET status = "Investigating" WHERE id = %s', (complaint_id,))
        conn.commit()
        log_activity(session['user_id'], f'Created FIR for complaint {complaint_id}', request.remote_addr)
        cursor.close()
        conn.close()
        flash('FIR created successfully, awaiting authority approval', 'success')
        return redirect(url_for('police.police_dashboard'))
    return render_template('police_create_fir.html', complaint_id=complaint_id)

@police_bp.route('/case_update/<int:complaint_id>', methods=['POST'])
@login_required
@role_required(['police', 'admin', 'authority'])
def add_case_update(complaint_id):
    update_text = request.form['update_text']
    is_internal = request.form.get('is_internal', False) == 'True'
    
    # Handle file upload
    filename = None
    if 'update_image' in request.files:
        file = request.files['update_image']
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))

    conn = get_db_connection()
    cursor = get_cursor(conn, dictionary=False)
    cursor.execute('INSERT INTO case_updates (complaint_id, update_text, updated_by, is_internal, evidence_image) VALUES (%s, %s, %s, %s, %s)', 
                   (complaint_id, update_text, session['user_id'], is_internal, filename))
    conn.commit()
    cursor.close()
    conn.close()
    flash('Case update added successfully.', 'success')
    return redirect(url_for('public.case_details', complaint_id=complaint_id))

@police_bp.route('/suspects')
@login_required
@role_required(['police', 'admin'])
def view_suspects():
    conn = get_db_connection()
    cursor = get_cursor(conn)
    cursor.execute('SELECT * FROM suspects ORDER BY CASE risk_level WHEN "Critical" THEN 1 WHEN "High" THEN 2 WHEN "Medium" THEN 3 ELSE 4 END')
    suspects = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('wanted_suspects.html', suspects=suspects)

@police_bp.route('/suspect/<int:suspect_id>')
@login_required
@role_required(['police', 'admin'])
def suspect_details(suspect_id):
    conn = get_db_connection()
    cursor = get_cursor(conn)
    cursor.execute('SELECT * FROM suspects WHERE id = %s', (suspect_id,))
    suspect = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if not suspect:
        flash('Suspect dossier not found.', 'danger')
        return redirect(url_for('police.view_suspects'))
        
    return render_template('suspect_details.html', suspect=suspect)

@police_bp.route('/verify_warrant/<int:suspect_id>')
@login_required
@role_required(['police', 'admin'])
def verify_warrant(suspect_id):
    conn = get_db_connection()
    cursor = get_cursor(conn)
    cursor.execute('SELECT * FROM suspects WHERE id = %s', (suspect_id,))
    suspect = cursor.fetchone()
    cursor.close()
    conn.close()
    
    # Simulation logic: If risk is high or critical, they usually have a warrant
    has_warrant = suspect['risk_level'] in ['Critical', 'High']
    import time
    # Simulate network delay for 'Wow' effect
    time.sleep(1.5)
    
    return render_template('warrant_result.html', suspect=suspect, has_warrant=has_warrant)

@police_bp.route('/share_intel/<int:suspect_id>')
@login_required
@role_required(['police', 'admin'])
def share_intel(suspect_id):
    conn = get_db_connection()
    cursor = get_cursor(conn)
    
    # Get suspect name
    cursor.execute('SELECT name FROM suspects WHERE id = %s', (suspect_id,))
    suspect = cursor.fetchone()
    
    if suspect:
        # Broadcast notification to all police and admin users
        message = f"INTEL SHARE: Officer {session.get('full_name')} shared tactical data on suspect {suspect['name']}."
        
        # Get all police and admin user IDs
        cursor.execute('SELECT id FROM users WHERE role IN ("police", "admin")')
        target_users = cursor.fetchall()
        
        for user in target_users:
            cursor.execute('INSERT INTO notifications (user_id, message) VALUES (%s, %s)', (user['id'], message))
            
        conn.commit()
        flash(f'Tactical intelligence for {suspect["name"]} has been shared with all active units.', 'success')
        log_activity(session['user_id'], f'Shared intel on suspect {suspect_id}', request.remote_addr)
    
    cursor.close()
    conn.close()
    return redirect(url_for('police.suspect_details', suspect_id=suspect_id))

@police_bp.route('/toggle_checklist/<int:step_id>')
@login_required
@role_required(['police', 'admin'])
def toggle_checklist(step_id):
    conn = get_db_connection()
    cursor = get_cursor(conn, dictionary=False)
    
    # Get current status and complaint_id
    cursor.execute('SELECT is_completed, complaint_id FROM case_checklist WHERE id = %s', (step_id,))
    step = cursor.fetchone()
    
    if step:
        new_status = 1 if step[0] == 0 else 0
        cursor.execute('UPDATE case_checklist SET is_completed = %s WHERE id = %s', (new_status, step_id))
        conn.commit()
        log_activity(session['user_id'], f'Toggled checklist step {step_id}', request.remote_addr)
        
    cursor.close()
    conn.close()
    return redirect(url_for('public.case_details', complaint_id=step[1]))

@police_bp.route('/link_suspect_to_case', methods=['POST'])
@login_required
@role_required(['police', 'admin'])
def link_suspect_to_case():
    complaint_id = request.form['complaint_id']
    suspect_id = request.form['suspect_id']
    
    conn = get_db_connection()
    cursor = get_cursor(conn, dictionary=False)
    
    try:
        cursor.execute('INSERT INTO case_suspects (complaint_id, suspect_id) VALUES (%s, %s)', (complaint_id, suspect_id))
        conn.commit()
        flash('Suspect successfully linked to this case file.', 'success')
    except:
        flash('Suspect already linked to this case.', 'info')
        
    cursor.close()
    conn.close()
    return redirect(url_for('public.case_details', complaint_id=complaint_id))

@police_bp.route('/create_csr/<int:complaint_id>', methods=['GET', 'POST'])
@login_required
@role_required('police')
def create_csr(complaint_id):
    if request.method == 'POST':
        description = request.form['description']
        conn = get_db_connection()
        cursor = get_cursor(conn, dictionary=False)
        cursor.execute('INSERT INTO csrs (complaint_id, police_id, description) VALUES (%s, %s, %s)',
                       (complaint_id, session['user_id'], description))
        conn.commit()
        log_activity(session['user_id'], f'Filed CSR for complaint {complaint_id}', request.remote_addr)
        cursor.close()
        conn.close()
        flash('Community Service Register filed successfully.', 'success')
        return redirect(url_for('police.police_dashboard'))
    return render_template('police_create_csr.html', complaint_id=complaint_id)

@police_bp.route('/download_fir/<int:fir_id>')
@login_required
@role_required(['police', 'admin', 'authority'])
def download_fir(fir_id):
    """Download FIR report as PDF"""
    try:
        # Verify FIR exists and belongs to current officer or is visible to them
        conn = get_db_connection()
        cursor = get_cursor(conn)
        cursor.execute('SELECT id, police_id FROM firs WHERE id = %s', (fir_id,))
        fir = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not fir:
            flash('FIR not found', 'danger')
            return redirect(url_for('police.police_dashboard'))
        
        # Generate PDF
        pdf_buffer = generate_fir_pdf(fir_id)
        
        if not pdf_buffer:
            flash('Error generating FIR PDF', 'danger')
            return redirect(url_for('police.police_dashboard'))
        
        # Log the download activity
        log_activity(session['user_id'], f'Downloaded FIR {fir_id}', request.remote_addr)
        
        # Send PDF file
        filename = get_fir_filename(fir_id)
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        flash(f'Error downloading FIR: {str(e)}', 'danger')
        return redirect(url_for('police.police_dashboard'))

@police_bp.route('/view_fir/<int:fir_id>')
@login_required
@role_required(['police', 'authority', 'admin'])
def view_fir(fir_id):
    """View FIR details"""
    conn = get_db_connection()
    cursor = get_cursor(conn)
    cursor.execute('''
        SELECT f.*, p.full_name as police_name, c.title, c.description, c.location,
               cat.name as category_name, u.full_name as complainant_name
        FROM firs f
        JOIN users p ON f.police_id = p.id
        JOIN complaints c ON f.complaint_id = c.id
        JOIN categories cat ON c.category_id = cat.id
        LEFT JOIN users u ON c.user_id = u.id
        WHERE f.id = %s
    ''', (fir_id,))
    
    fir = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if not fir:
        flash('FIR not found', 'danger')
        return redirect(url_for('police.police_dashboard'))
    
    return render_template('view_fir.html', fir=fir)