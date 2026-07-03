from flask import Blueprint, render_template, request, redirect, url_for, flash, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app import get_db
from config import Config
import os

student_bp = Blueprint('student', __name__)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@student_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'student':
        return redirect(url_for('admin.dashboard'))

    conn   = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        'SELECT c.*, cat.name AS category_name FROM complaints c'
        ' JOIN categories cat ON c.category_id = cat.id'
        ' WHERE c.student_id = %s ORDER BY c.created_at DESC',
        (current_user.id,)
    )
    complaints = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) AS cnt FROM complaints WHERE student_id = %s", (current_user.id,))
    total = cursor.fetchone()['cnt']

    cursor.execute("SELECT COUNT(*) AS cnt FROM complaints WHERE student_id = %s AND status='pending'", (current_user.id,))
    pending = cursor.fetchone()['cnt']

    cursor.execute("SELECT COUNT(*) AS cnt FROM complaints WHERE student_id = %s AND status='in_review'", (current_user.id,))
    in_review = cursor.fetchone()['cnt']

    cursor.execute("SELECT COUNT(*) AS cnt FROM complaints WHERE student_id = %s AND status='resolved'", (current_user.id,))
    resolved = cursor.fetchone()['cnt']

    conn.close()
    return render_template('student/dashboard.html',
        complaints=complaints,
        total=total,
        pending=pending,
        in_review=in_review,
        resolved=resolved
    )

@student_bp.route('/submit', methods=['GET', 'POST'])
@login_required
def submit_complaint():
    conn   = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM categories')
    categories = cursor.fetchall()

    if request.method == 'POST':
        title       = request.form['title']
        description = request.form['description']
        category_id = request.form['category_id']
        priority    = request.form['priority']

        cursor.execute(
            'INSERT INTO complaints (title, description, student_id, category_id, priority)'
            ' VALUES (%s, %s, %s, %s, %s)',
            (title, description, current_user.id, category_id, priority)
        )
        conn.commit()
        complaint_id = cursor.lastrowid

        files = request.files.getlist('evidence')
        for file in files:
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
                file.save(filepath)
                file_type = filename.rsplit('.', 1)[1].lower()
                cursor.execute(
                    'INSERT INTO evidence (complaint_id, file_name, file_path, file_type)'
                    ' VALUES (%s, %s, %s, %s)',
                    (complaint_id, filename, filepath, file_type)
                )
        conn.commit()
        conn.close()
        flash('Complaint submitted successfully!', 'success')
        return redirect(url_for('student.dashboard'))

    conn.close()
    return render_template('student/submit_complaint.html', categories=categories)

@student_bp.route('/complaints/<int:complaint_id>')
@login_required
def view_complaint(complaint_id):
    conn   = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        'SELECT c.*, cat.name AS category_name FROM complaints c'
        ' JOIN categories cat ON c.category_id = cat.id'
        ' WHERE c.id = %s AND c.student_id = %s',
        (complaint_id, current_user.id)
    )
    complaint = cursor.fetchone()
    cursor.execute('SELECT * FROM evidence WHERE complaint_id = %s', (complaint_id,))
    evidence  = cursor.fetchall()
    conn.close()
    return render_template('student/my_complaints.html',
                           complaint=complaint, evidence=evidence)

@student_bp.route('/uploads/<filename>')
@login_required
def uploaded_file(filename):
    return send_from_directory(Config.UPLOAD_FOLDER, filename)