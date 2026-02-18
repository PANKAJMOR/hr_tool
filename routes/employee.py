from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from utils.auth import AuthService
from utils.email_service import EmailService
from utils.session_manager import set_session, clear_session, get_current_user
from utils.db import execute_query, execute_single, get_db_connection
from datetime import date

employee_bp = Blueprint('employee', __name__)

SECTIONS = ['gratuity', 'pf', 'insurance', 'settlement']

def employee_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        user = get_current_user()
        if not user or user.get('role') != 'employee':
            flash('Please log in to continue.', 'warning')
            return redirect(url_for('employee.index'))
        return f(*args, **kwargs)
    return decorated

def calculate_age(dob_str):
    try:
        dob = date.fromisoformat(str(dob_str))
        today = date.today()
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    except:
        return 99

def clean_date(value):
    """Convert empty string to None for PostgreSQL date fields"""
    if not value or str(value).strip() == '':
        return None
    return value

# ── AUTH ──────────────────────────────────

@employee_bp.route('/')
def index():
    return render_template('employee/login.html')

@employee_bp.route('/send-otp', methods=['POST'])
def send_otp():
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    if not email:
        return jsonify({'success': False, 'message': 'Email is required'}), 400
    employee = AuthService.verify_employee_email(email)
    if not employee:
        return jsonify({'success': False, 'message': 'Email not found in employee records'}), 404
    otp_code = AuthService.create_otp(email)
    if EmailService.send_otp_email(email, otp_code):
        return jsonify({'success': True, 'message': 'OTP sent to your email'})
    else:
        return jsonify({'success': False, 'message': 'Failed to send OTP. Please try again.'}), 500

@employee_bp.route('/verify-otp', methods=['POST'])
def verify_otp():
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    otp_code = data.get('otp', '').strip()
    if not email or not otp_code:
        return jsonify({'success': False, 'message': 'Email and OTP are required'}), 400
    if AuthService.verify_otp(email, otp_code):
        employee = AuthService.verify_employee_email(email)
        set_session({'id': employee['id'], 'email': employee['email'], 'full_name': employee['full_name'], 'role': 'employee'})
        return jsonify({'success': True, 'redirect': url_for('employee.dashboard')})
    else:
        return jsonify({'success': False, 'message': 'Invalid or expired OTP'}), 401

@employee_bp.route('/logout')
def logout():
    clear_session()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('employee.index'))

# ── DASHBOARD ─────────────────────────────

@employee_bp.route('/dashboard')
@employee_required
def dashboard():
    user = get_current_user()
    submission = execute_single(
        "SELECT is_submitted, edit_allowed, submitted_at FROM employee_submissions WHERE employee_id = %s",
        (user['id'],)
    )
    return render_template('employee/dashboard.html', user=user, submission=submission)

# ── NOMINATION FORM ───────────────────────

@employee_bp.route('/nomination-form')
@employee_required
def nomination_form():
    user = get_current_user()
    submission = execute_single(
        "SELECT is_submitted, edit_allowed FROM employee_submissions WHERE employee_id = %s",
        (user['id'],)
    )
    if submission and submission['is_submitted'] and not submission['edit_allowed']:
        flash('Your form is already submitted. Contact HR to request edit access.', 'warning')
        return redirect(url_for('employee.dashboard'))

    existing = {}
    for section in SECTIONS:
        rows = execute_query(
            "SELECT * FROM nominations WHERE employee_id = %s AND section_type = %s ORDER BY id",
            (user['id'], section), fetch=True
        )
        existing[section] = [dict(r) for r in rows] if rows else []

    return render_template('employee/nomination_form.html', user=user, existing=existing, sections=SECTIONS)

@employee_bp.route('/save-nominations', methods=['POST'])
@employee_required
def save_nominations():
    user = get_current_user()
    data = request.get_json()
    nominations = data.get('nominations', {})

    # Validate all sections
    errors = []
    for section in SECTIONS:
        nominees = nominations.get(section, [])
        if not nominees:
            errors.append(f'{section.upper()}: At least 1 nominee is required')
            continue
        if len(nominees) > 4:
            errors.append(f'{section.upper()}: Maximum 4 nominees allowed')
            continue
        total = sum(float(n.get('percentage_share', 0)) for n in nominees)
        if abs(total - 100.0) > 0.01:
            errors.append(f'{section.upper()}: Total percentage must equal 100% (currently {total:.1f}%)')

    if errors:
        return jsonify({'success': False, 'errors': errors}), 400

    # Single transaction — DELETE + all INSERTs in one connection
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Delete existing nominations
        cursor.execute(
            "DELETE FROM nominations WHERE employee_id = %s", (user['id'],)
        )

        # Insert all nominees
        for section, nominees in nominations.items():
            for nominee in nominees:
                dob = clean_date(nominee.get('date_of_birth'))
                age = calculate_age(dob) if dob else 99
                guardian_required = age < 18

                cursor.execute("""
                    INSERT INTO nominations (
                        employee_id, section_type, nominee_name, relationship,
                        date_of_birth, percentage_share, email, contact_number,
                        guardian_required, guardian_name, guardian_relationship,
                        guardian_phone, guardian_email, guardian_dob
                    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """, (
                    user['id'], section,
                    nominee.get('nominee_name'), nominee.get('relationship'),
                    dob,
                    float(nominee.get('percentage_share')),
                    nominee.get('email'), nominee.get('contact_number'),
                    guardian_required,
                    nominee.get('guardian_name') if guardian_required else None,
                    nominee.get('guardian_relationship') if guardian_required else None,
                    nominee.get('guardian_phone') if guardian_required else None,
                    nominee.get('guardian_email') if guardian_required else None,
                    clean_date(nominee.get('guardian_dob')) if guardian_required else None,
                ))

        # Update submission status
        existing_sub = execute_single(
            "SELECT id FROM employee_submissions WHERE employee_id = %s", (user['id'],)
        )
        if existing_sub:
            cursor.execute("""
                UPDATE employee_submissions
                SET is_submitted = TRUE, edit_allowed = FALSE, submitted_at = NOW()
                WHERE employee_id = %s
            """, (user['id'],))
        else:
            cursor.execute("""
                INSERT INTO employee_submissions (employee_id, is_submitted, edit_allowed, submitted_at)
                VALUES (%s, TRUE, FALSE, NOW())
            """, (user['id'],))

        conn.commit()   # ← single commit for everything
        conn.close()
        return jsonify({'success': True, 'redirect': url_for('employee.dashboard')})

    except Exception as e:
        conn.rollback()  # ← if anything fails, undo everything including DELETE
        conn.close()
        return jsonify({'success': False, 'message': f'Error saving: {str(e)}'}), 500

# ── VIEW NOMINATIONS ──────────────────────

@employee_bp.route('/view-nominations')
@employee_required
def view_nominations():
    user = get_current_user()
    all_nominations = {}
    for section in SECTIONS:
        rows = execute_query(
            "SELECT * FROM nominations WHERE employee_id = %s AND section_type = %s ORDER BY id",
            (user['id'], section), fetch=True
        )
        all_nominations[section] = [dict(r) for r in rows] if rows else []

    submission = execute_single(
        "SELECT submitted_at FROM employee_submissions WHERE employee_id = %s", (user['id'],)
    )
    return render_template('employee/view_nominations.html',
                           user=user, nominations=all_nominations,
                           submission=submission, sections=SECTIONS)