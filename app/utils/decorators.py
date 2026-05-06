from functools import wraps
from flask import session, redirect, url_for, flash

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(roles):
    if isinstance(roles, str):
        roles = [roles]
        
    # DYSP and DSP are higher-ranking police officers; give them police and authority access
    expanded_roles = list(roles)
    if 'police' in roles or 'authority' in roles:
        if 'dysp' not in expanded_roles:
            expanded_roles.append('dysp')
        if 'dsp' not in expanded_roles:
            expanded_roles.append('dsp')
            
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if session.get('role') not in expanded_roles:
                flash(f'Access restricted to {", ".join(roles)} roles.', 'danger')
                return redirect(url_for('auth.login'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator
