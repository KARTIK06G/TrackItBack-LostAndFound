import os
from flask import Flask, render_template, redirect, url_for, send_from_directory
from flask_login import LoginManager
from config import Config
from models import db
from models.user import User

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Make sure uploads folder exists 
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints 
    from routes.auth import auth_bp
    from routes.items import items_bp
    from routes.matches import matches_bp
    from routes.claims import claims_bp
    from routes.chat import chat_bp
    from routes.admin import admin_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(items_bp)
    app.register_blueprint(matches_bp)
    app.register_blueprint(claims_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(admin_bp)

    @app.route('/')
    def index():
        # Redirect index to dashboard or login
        return redirect(url_for('auth.login'))

    @app.route('/uploads/<filename>')
    def uploaded_file(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    with app.app_context():
        db.create_all()

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
