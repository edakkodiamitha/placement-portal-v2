"""
__init__.py - Application Factory
=================================
This file creates and configures the Flask application.
Uses the Application Factory pattern for flexibility and testing.

Key Components:
    - SQLAlchemy: Database ORM
    - Flask-Login: User session management
    - Blueprints: Modular route organization
"""

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config
from datetime import datetime
import os

# =============================================================================
# EXTENSION INITIALIZATION
# =============================================================================
# Create extension instances (not bound to app yet)
db = SQLAlchemy()                    # Database ORM
login_manager = LoginManager()        # User session management

# Configure Flask-Login
login_manager.login_view = 'auth.login'           # Redirect here if not logged in
login_manager.login_message_category = 'info'     # Flash message category


# =============================================================================
# APPLICATION FACTORY
# =============================================================================
def create_app(config_class=Config):
    """
    Create and configure the Flask application.
    
    This is the Application Factory pattern - it allows creating
    multiple app instances with different configs (useful for testing).
    
    Args:
        config_class: Configuration class to use (default: Config)
    
    Returns:
        Configured Flask application instance
    """
    # Create Flask app instance
    app = Flask(__name__)
    
    # Load configuration from config class
    app.config.from_object(config_class)
    
    # =========================================================================
    # CONTEXT PROCESSOR - Make variables available in all templates
    # =========================================================================
    @app.context_processor
    def inject_now():
        """
        Inject current datetime into all templates.
        Usage in template: {{ now }} gives current UTC time
        """
        return {'now': datetime.utcnow()}
    
    # =========================================================================
    # SETUP
    # =========================================================================
    # Create upload folder if it doesn't exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # Initialize extensions with app
    db.init_app(app)           # Bind SQLAlchemy to app
    login_manager.init_app(app) # Bind Flask-Login to app
    
    # =========================================================================
    # REGISTER BLUEPRINTS
    # =========================================================================
    # Blueprints organize routes into modular components
    from app.routes.auth import auth_bp
    from app.routes.admin import admin_bp
    from app.routes.company import company_bp
    from app.routes.student import student_bp
    from app.routes.main import main_bp
    
    # Register each blueprint with URL prefix
    app.register_blueprint(main_bp)                              # / (home page)
    app.register_blueprint(auth_bp, url_prefix='/auth')          # /auth/*
    app.register_blueprint(admin_bp, url_prefix='/admin')        # /admin/*
    app.register_blueprint(company_bp, url_prefix='/company')    # /company/*
    app.register_blueprint(student_bp, url_prefix='/student')    # /student/*
    
    return app
