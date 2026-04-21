"""
Placement Portal V2 - Flask API Backend
========================================
RESTful API with JWT authentication, Redis caching, and Celery jobs
"""

from flask import Flask, jsonify
from flask_cors import CORS
from datetime import timedelta
import os

# Import shared extensions
from extensions import db, jwt, cache


def create_app(config_name='default'):
    """Application factory"""
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'placement-portal-v2-secret')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///../instance/placement_portal.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # JWT Configuration
    app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-key-v2')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)
    app.config['JWT_REFRESH_TOKEN_EXPIRES'] = timedelta(days=30)
    
    # Cache Configuration (use simple cache for dev, redis for prod)
    app.config['CACHE_TYPE'] = os.environ.get('CACHE_TYPE', 'simple')
    app.config['CACHE_REDIS_URL'] = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    app.config['CACHE_DEFAULT_TIMEOUT'] = 300
    
    # File uploads
    app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'uploads')
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
    
    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    cache.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Register blueprints
    from api.auth import auth_bp
    from api.admin import admin_bp
    from api.company import company_bp
    from api.student import student_bp
    from api.drives import drives_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(company_bp, url_prefix='/api/company')
    app.register_blueprint(student_bp, url_prefix='/api/student')
    app.register_blueprint(drives_bp, url_prefix='/api/drives')
    
    # Health check
    @app.route('/api/health')
    def health():
        return jsonify({'status': 'healthy', 'version': '2.0'})
    
    # JWT error handlers
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({'error': 'Token expired', 'message': 'Please login again'}), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({'error': 'Invalid token'}), 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({'error': 'Authorization required'}), 401
    
    # Create tables
    with app.app_context():
        db.create_all()
        init_admin()
    
    return app


def init_admin():
    """Create default admin user if not exists"""
    from models import User
    from werkzeug.security import generate_password_hash
    
    admin = User.query.filter_by(email='admin@placement.edu').first()
    if not admin:
        admin = User(
            email='admin@placement.edu',
            username='admin',
            password_hash=generate_password_hash('admin123'),
            role='admin',
            is_active=True,
            is_approved=True
        )
        db.session.add(admin)
        db.session.commit()
        print("✓ Admin created: admin@placement.edu / admin123")


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
