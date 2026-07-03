from flask_login import UserMixin
from app import login_manager, get_db

class User(UserMixin):
    def __init__(self, id, name, email, role):
        self.id    = id
        self.name  = name
        self.email = email
        self.role  = role

@login_manager.user_loader
def load_user(user_id):
    conn   = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM users WHERE id = %s', (user_id,))
    user = cursor.fetchone()
    conn.close()
    if user:
        return User(user['id'], user['name'], user['email'], user['role'])
    return None