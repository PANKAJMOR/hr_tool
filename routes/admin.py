from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from utils.auth import AuthService
from utils.session_manager import login_required, set_session, clear_session
from utils.db import execute_query, execute_single

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Admin login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Verify admin credentials
        admin = AuthService.verify_admin(username, password)
        
        if admin:
            set_session(admin)
            flash('Login successful!', 'success')
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
    
    return render_template('admin/login.html')

@admin_bp.route('/dashboard')
@login_required(role='admin')
def dashboard():
    """Admin dashboard"""
    # Get statistics
    stats_query = """
        SELECT 
            (SELECT COUNT(*) FROM employees) as total_employees,
            (SELECT COUNT(*) FROM hr_users WHERE is_active = TRUE) as total_hr,
            (SELECT COUNT(*) FROM employee_submissions WHERE is_submitted = TRUE) as submitted_forms,
            (SELECT COUNT(*) FROM employees) - 
            (SELECT COUNT(*) FROM employee_submissions WHERE is_submitted = TRUE) as pending_forms
    """
    stats = execute_single(stats_query)
    
    return render_template('admin/dashboard.html', stats=stats)

@admin_bp.route('/logout')
def logout():
    """Admin logout"""
    clear_session()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('admin.login'))

@admin_bp.route('/manage-hr')
@login_required(role='admin')
def manage_hr():
    """Manage HR users - placeholder"""
    flash('HR management feature coming in Phase 6.', 'info')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/upload-employees')
@login_required(role='admin')
def upload_employees():
    """Upload employee list - placeholder"""
    flash('Employee upload feature coming in Phase 6.', 'info')
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/view-logs')
@login_required(role='admin')
def view_logs():
    """View system logs - placeholder"""
    flash('System logs feature coming in Phase 6.', 'info')
    return redirect(url_for('admin.dashboard'))