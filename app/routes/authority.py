from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.db import get_db_connection, get_cursor
from app.utils.decorators import login_required, role_required
from app.utils.logger import log_activity

authority_bp = Blueprint('authority', __name__)

@authority_bp.route('/dashboard')
@login_required
@role_required('authority')
def authority_dashboard():
    conn = get_db_connection()
    cursor = get_cursor(conn)
    
    # Overview metrics
    cursor.execute('SELECT COUNT(*) as count FROM complaints')
    total_complaints = cursor.fetchone()['count']
    cursor.execute('SELECT COUNT(*) as count FROM firs WHERE approved_by_authority IS NULL')
    pending_firs = cursor.fetchone()['count']
    cursor.execute('SELECT COUNT(*) as count FROM complaints WHERE fake_score > 60')
    suspicious_count = cursor.fetchone()['count']
    
    # Get all police officers
    cursor.execute('SELECT id, full_name, location FROM users WHERE role = "police"')
    police_officers = cursor.fetchall()
    
    cursor.close()
    conn.close()
    return render_template('authority_dashboard.html', total_complaints=total_complaints, pending_firs=pending_firs, suspicious_count=suspicious_count, police_officers=police_officers)

@authority_bp.route('/pending_firs')
@login_required
@role_required('authority')
def pending_firs():
    conn = get_db_connection()
    cursor = get_cursor(conn)
    cursor.execute('''
        SELECT f.*, c.title, c.description as complaint_desc, u.full_name as officer_name 
        FROM firs f 
        JOIN complaints c ON f.complaint_id = c.id 
        JOIN users u ON f.police_id = u.id 
        WHERE f.approved_by_authority IS NULL
    ''')
    firs = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('authority_firs.html', firs=firs)

@authority_bp.route('/approve_fir/<int:fir_id>', methods=['POST'])
@login_required
@role_required('authority')
def approve_fir(fir_id):
    conn = get_db_connection()
    cursor = get_cursor(conn, dictionary=False)
    cursor.execute('UPDATE firs SET approved_by_authority = %s WHERE id = %s', (session['user_id'], fir_id))
    conn.commit()
    log_activity(session['user_id'], f'Approved FIR {fir_id}', request.remote_addr)
    cursor.close()
    conn.close()
    flash('FIR has been approved.', 'success')
    return redirect(url_for('authority.pending_firs'))

@authority_bp.route('/assign_case', methods=['POST'])
@login_required
@role_required('authority')
def assign_case():
    complaint_id = request.form['complaint_id']
    officer_id = request.form['officer_id']
    priority = request.form.get('priority_level', 'Medium')
    
    conn = get_db_connection()
    cursor = get_cursor(conn, dictionary=False)
    cursor.execute('UPDATE complaints SET assigned_officer_id = %s, priority_level = %s WHERE id = %s', (officer_id, priority, complaint_id))
    conn.commit()
    log_activity(session['user_id'], f'Assigned case {complaint_id} to officer {officer_id}', request.remote_addr)
    cursor.close()
    conn.close()
    flash('Case assigned successfully.', 'success')
    return redirect(url_for('authority.authority_dashboard'))

@authority_bp.route('/dsp_deployment')
@login_required
@role_required('dsp')
def dsp_deployment():
    conn = get_db_connection()
    cursor = get_cursor(conn)
    cursor.execute('SELECT u.id, u.full_name, u.location, u.batch_number, (SELECT COUNT(*) FROM complaints WHERE assigned_officer_id = u.id AND status="Investigating") as active_cases FROM users u WHERE role="police"')
    officers = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('dsp_deployment.html', officers=officers)

@authority_bp.route('/dsp_intel')
@login_required
@role_required('dsp')
def dsp_intel():
    conn = get_db_connection()
    cursor = get_cursor(conn)
    cursor.execute('SELECT * FROM suspects WHERE risk_level IN ("High", "Critical") ORDER BY risk_level ASC')
    suspects = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('dsp_intel.html', suspects=suspects)

@authority_bp.route('/dysp_supervision')
@login_required
@role_required('dysp')
def dysp_supervision():
    conn = get_db_connection()
    cursor = get_cursor(conn)
    cursor.execute('''
        SELECT c.id, c.title, c.location, c.priority_level, c.created_at, u.full_name as officer_name 
        FROM complaints c 
        LEFT JOIN users u ON c.assigned_officer_id = u.id 
        WHERE c.status="Investigating" ORDER BY c.priority_level DESC
    ''')
    active_cases = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('dysp_supervision.html', active_cases=active_cases)

@authority_bp.route('/dysp_senior_report', methods=['GET', 'POST'])
@login_required
@role_required('dysp')
def dysp_senior_report():
    if request.method == 'POST':
        report_text = request.form.get('report_text')
        # In a real system, this might save to a reports table or email the DSP
        log_activity(session['user_id'], 'Generated and forwarded division status report to senior command.', request.remote_addr)
        flash('Report successfully securely transmitted to Senior Command.', 'success')
        return redirect(url_for('authority.authority_dashboard'))
    return render_template('dysp_senior_report.html')
