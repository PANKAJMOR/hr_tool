from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from utils.auth import AuthService
from utils.session_manager import login_required, set_session, clear_session
from utils.db import execute_query, execute_single

hr_bp = Blueprint('hr', __name__, url_prefix='/hr')

@hr_bp.route('/login', methods=['GET', 'POST'])
def login():
    """HR login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Verify HR credentials
        hr_user = AuthService.verify_hr(username, password)
        
        if hr_user:
            set_session(hr_user)
            flash('Login successful!', 'success')
            return redirect(url_for('hr.dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
    
    return render_template('hr/login.html')

@hr_bp.route('/dashboard')
@login_required(role='hr')
def dashboard():
    """HR dashboard"""
    # Get all employee submissions
    query = """
        SELECT 
            e.id,
            e.email,
            e.full_name,
            e.employee_code,
            e.department,
            COALESCE(es.is_submitted, FALSE) as is_submitted,
            COALESCE(es.edit_allowed, FALSE) as edit_allowed,
            es.submitted_at
        FROM employees e
        LEFT JOIN employee_submissions es ON e.id = es.employee_id
        ORDER BY e.full_name
    """
    employees = execute_query(query, fetch=True)
    
    return render_template('hr/dashboard.html', employees=employees)

@hr_bp.route('/toggle-edit/<int:employee_id>', methods=['POST'])
@login_required(role='hr')
def toggle_edit(employee_id):
    """Toggle edit access for an employee"""
    data = request.get_json()
    enable = data.get('enable', False)
    
    try:
        query = """
            UPDATE employee_submissions 
            SET edit_allowed = %s 
            WHERE employee_id = %s
        """
        execute_query(query, (enable, employee_id))
        
        return jsonify({'success': True, 'message': 'Edit access updated'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@hr_bp.route('/view-employee/<int:employee_id>')
@login_required(role='hr')
def view_employee(employee_id):
    employee = execute_single(
        "SELECT * FROM employees WHERE id = %s", (employee_id,)
    )
    if not employee:
        flash('Employee not found.', 'danger')
        return redirect(url_for('hr.dashboard'))

    submission = execute_single(
        "SELECT * FROM employee_submissions WHERE employee_id = %s", (employee_id,)
    )

    sections = ['gratuity', 'pf', 'insurance', 'settlement']
    nominations = {}
    for section in sections:
        rows = execute_query(
            "SELECT * FROM nominations WHERE employee_id = %s AND section_type = %s ORDER BY id",
            (employee_id, section), fetch=True
        )
        nominations[section] = [dict(r) for r in rows] if rows else []

    return render_template('hr/view_employee.html',
                           employee=employee,
                           submission=submission,
                           nominations=nominations,
                           sections=sections)

@hr_bp.route('/logout')
def logout():
    """HR logout"""
    clear_session()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('hr.login'))