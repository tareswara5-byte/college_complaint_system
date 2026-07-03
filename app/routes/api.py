from flask import Blueprint, jsonify
from app import get_db

api_bp = Blueprint('api', __name__)

@api_bp.route('/complaints')
def get_complaints():
    conn   = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        'SELECT c.id, c.title, c.status, c.priority, c.created_at,'
        ' u.name AS student_name, cat.name AS category'
        ' FROM complaints c'
        ' JOIN users u ON c.student_id = u.id'
        ' JOIN categories cat ON c.category_id = cat.id'
        ' ORDER BY c.created_at DESC'
    )
    complaints = cursor.fetchall()
    conn.close()
    for c in complaints:
        c['created_at'] = str(c['created_at'])
    return jsonify({'complaints': complaints, 'count': len(complaints)})

@api_bp.route('/complaints/<int:complaint_id>')
def get_complaint(complaint_id):
    conn   = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        'SELECT c.*, u.name AS student_name, cat.name AS category'
        ' FROM complaints c'
        ' JOIN users u ON c.student_id = u.id'
        ' JOIN categories cat ON c.category_id = cat.id'
        ' WHERE c.id = %s', (complaint_id,)
    )
    complaint = cursor.fetchone()
    conn.close()
    if not complaint:
        return jsonify({'error': 'Not found'}), 404
    complaint['created_at'] = str(complaint['created_at'])
    complaint['updated_at'] = str(complaint['updated_at'])
    return jsonify(complaint)

@api_bp.route('/categories')
def get_categories():
    conn   = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM categories')
    cats = cursor.fetchall()
    conn.close()
    return jsonify({'categories': cats})