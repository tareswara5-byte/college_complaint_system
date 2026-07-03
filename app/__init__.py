from flask import Flask
from flask_login import LoginManager
import mysql.connector
from config import Config
import os

login_manager = LoginManager()

def get_db():
    conn = mysql.connector.connect(
        host     = Config.MYSQL_HOST,
        user     = Config.MYSQL_USER,
        password = Config.MYSQL_PASSWORD,
        database = Config.MYSQL_DATABASE
    )
    return conn

def create_app():
    app = Flask(__name__, template_folder='templates')
    app.config.from_object(Config)

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'

    from app.routes.auth    import auth_bp
    from app.routes.student import student_bp
    from app.routes.admin   import admin_bp
    from app.routes.api     import api_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp, url_prefix='/student')
    app.register_blueprint(admin_bp,   url_prefix='/admin')
    app.register_blueprint(api_bp,     url_prefix='/api')

    return app
