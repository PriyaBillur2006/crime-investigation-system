from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.db import get_db_connection, get_cursor
from app.utils.decorators import login_required, role_required
from app.utils.logger import log_activity
from app.utils.duplicate_detection import detect_duplicate_complaints, mark_as_duplicate

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard')
@login_required
@role_required('admin')
def admin_dashboard():
    conn = get_db_connection()
    cursor = get_cursor(conn)
    cursor.execute('SELECT COUNT(*) as count FROM complaints')
    total_complaints = cursor.fetchone()['count']
    cursor.execute('SELECT COUNT(*) as count FROM users WHERE role="police"')
    total_police = cursor.fetchone()['count']
    cursor.execute('SELECT COUNT(*) as count FROM complaints WHERE status="Solved"')
    solved_cases = cursor.fetchone()['count']
    
    cursor.execute('SELECT c.*, cat.name as category_name, u.full_name as reported_by FROM complaints c JOIN categories cat ON c.category_id = cat.id LEFT JOIN users u ON c.user_id = u.id ORDER BY c.created_at DESC LIMIT 5')
    recent_crimes = cursor.fetchall()
    
    cursor.close()
    conn.close()
    return render_template('admin_dashboard.html', total_complaints=total_complaints, total_police=total_police, solved_cases=solved_cases, recent_crimes=recent_crimes)

@admin_bp.route('/categories', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def manage_categories():
    conn = get_db_connection()
    cursor = get_cursor(conn)
    
    if request.method == 'POST':
        name = request.form['name']
        cursor.execute('INSERT INTO categories (name) VALUES (%s)', (name,))
        conn.commit()
        log_activity(session['user_id'], f'Added category: {name}', request.remote_addr)
        flash('Category added', 'success')
        
    cursor.execute('SELECT * FROM categories')
    categories = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('admin_categories.html', categories=categories)

@admin_bp.route('/users')
@login_required
@role_required('admin')
def manage_users():
    conn = get_db_connection()
    cursor = get_cursor(conn)
    cursor.execute('SELECT * FROM users')
    users = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('admin_users.html', users=users)

@admin_bp.route('/activity_logs')
@login_required
@role_required('admin')
def activity_logs():
    conn = get_db_connection()
    cursor = get_cursor(conn)
    cursor.execute('SELECT a.*, u.username FROM activity_logs a JOIN users u ON a.user_id = u.id ORDER BY a.created_at DESC LIMIT 100')
    logs = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('admin_logs.html', logs=logs)

@admin_bp.route('/duplicates')
@login_required
@role_required('admin')
def duplicate_detection():
    conn = get_db_connection()
    cursor = get_cursor(conn)
    
    # Get all pending and active complaints to check for duplicates
    cursor.execute('SELECT * FROM complaints WHERE status != "Solved" AND status != "Rejected" ORDER BY created_at DESC')
    all_complaints = cursor.fetchall()
    
    duplicate_clusters = []
    processed_ids = set()
    
    for comp in all_complaints:
        if comp['id'] in processed_ids:
            continue
            
        # Find similar complaints for this specific complaint
        similar = detect_duplicate_complaints(
            comp['title'], 
            comp['description'], 
            comp['location'], 
            comp['category_id'], 
            threshold=0.65 # Lower threshold for admin audit
        )
        
        # Filter out self and already processed
        similar = [s for s in similar if s['complaint_id'] != comp['id'] and s['complaint_id'] not in processed_ids]
        
        if similar:
            cluster = {
                'original': comp,
                'duplicates': similar
            }
            duplicate_clusters.append(cluster)
            # Mark all as processed to avoid redundant clusters
            processed_ids.add(comp['id'])
            for s in similar:
                processed_ids.add(s['complaint_id'])
                
    cursor.close()
    conn.close()
    return render_template('admin_duplicates.html', clusters=duplicate_clusters)

@admin_bp.route('/mark_duplicate/<int:original_id>/<int:duplicate_id>', methods=['POST'])
@login_required
@role_required('admin')
def admin_mark_duplicate(original_id, duplicate_id):
    success = mark_as_duplicate(original_id, duplicate_id)
    if success:
        flash(f'Complaint #{duplicate_id} marked as duplicate of #{original_id}', 'success')
    else:
        flash('Error marking complaint as duplicate', 'danger')
    return redirect(url_for('admin.duplicate_detection'))
