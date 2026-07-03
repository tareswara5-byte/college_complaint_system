from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from functools import wraps
from app import get_db

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    conn   = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) AS cnt FROM complaints WHERE status='pending'")
    pending = cursor.fetchone()['cnt']

    cursor.execute("SELECT COUNT(*) AS cnt FROM complaints WHERE status='in_review'")
    in_review = cursor.fetchone()['cnt']

    cursor.execute("SELECT COUNT(*) AS cnt FROM complaints WHERE status='resolved'")
    resolved = cursor.fetchone()['cnt']

    cursor.execute("SELECT COUNT(*) AS cnt FROM complaints")
    total = cursor.fetchone()['cnt']

    conn.close()
    return render_template('admin/dashboard.html',
        pending=pending, in_review=in_review,
        resolved=resolved, total=total)

@admin_bp.route('/complaints')
@login_required
@admin_required
def complaints():
    conn   = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        'SELECT c.*, u.name AS student_name, cat.name AS category_name'
        ' FROM complaints c'
        ' JOIN users u ON c.student_id = u.id'
        ' JOIN categories cat ON c.category_id = cat.id'
        ' ORDER BY c.created_at DESC'
    )
    all_complaints = cursor.fetchall()
    conn.close()
    return render_template('admin/complaints.html', complaints=all_complaints)

@admin_bp.route('/complaints/<int:complaint_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def complaint_detail(complaint_id):
    conn   = get_db()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        status         = request.form['status']
        admin_response = request.form['admin_response']
        cursor.execute(
            'UPDATE complaints SET status=%s, admin_response=%s WHERE id=%s',
            (status, admin_response, complaint_id)
        )
        conn.commit()
        flash('Complaint updated!', 'success')

    cursor.execute(
        'SELECT c.*, u.name AS student_name, cat.name AS category_name'
        ' FROM complaints c'
        ' JOIN users u ON c.student_id = u.id'
        ' JOIN categories cat ON c.category_id = cat.id'
        ' WHERE c.id = %s', (complaint_id,)
    )
    complaint = cursor.fetchone()
    cursor.execute('SELECT * FROM evidence WHERE complaint_id = %s', (complaint_id,))
    evidence  = cursor.fetchall()
    conn.close()
    return render_template('admin/complaint_detail.html',
                           complaint=complaint, evidence=evidence)