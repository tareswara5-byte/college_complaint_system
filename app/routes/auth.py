from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from app import get_db
from app.models import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def landing():
    return render_template('landing.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name       = request.form['name']
        email      = request.form['email']
        password   = request.form['password']
        college_id = request.form['college_id']
        role       = request.form.get('role', 'student')

        hashed_pw = generate_password_hash(password)

        conn   = get_db()
        cursor = conn.cursor()
        try:
            cursor.execute(
                'INSERT INTO users (name, email, password, role, college_id)'
                ' VALUES (%s, %s, %s, %s, %s)',
                (name, email, hashed_pw, role, college_id)
            )
            conn.commit()
            flash('Registered successfully! Please log in.', 'success')
            return redirect(url_for('auth.login'))
        except:
            flash('Email already registered.', 'danger')
        finally:
            conn.close()

    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form['email']
        password = request.form['password']

        conn   = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM users WHERE email = %s', (email,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user['password'], password):
            user_obj = User(user['id'], user['name'], user['email'], user['role'])
            login_user(user_obj)
            if user['role'] == 'admin':
                return redirect(url_for('admin.dashboard'))
            return redirect(url_for('student.dashboard'))
        else:
            flash('Invalid email or password.', 'danger')

    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('auth.login'))