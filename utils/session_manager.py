from functools import wraps
from flask import session, redirect, url_for, flash

def login_required(role=None):
    """Decorator to protect routes"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user' not in session:
                flash('Please log in to access this page.', 'warning')
                
                if role == 'admin':
                    return redirect(url_for('admin.login'))
                elif role == 'hr':
                    return redirect(url_for('hr.login'))
                else:
                    return redirect(url_for('employee.login'))
            
            # Check role if specified
            if role and session.get('user', {}).get('role') != role:
                flash('Unauthorized access.', 'danger')
                return redirect(url_for('employee.login'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def set_session(user_data):
    """Set user session"""
    session['user'] = user_data
    session.permanent = True

def clear_session():
    """Clear user session"""
    session.clear()

def get_current_user():
    """Get current logged in user"""
    return session.get('user', None)