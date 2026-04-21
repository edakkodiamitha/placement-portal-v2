"""
config.py - Application Configuration
======================================
Contains all configuration settings for the Flask application.

Configuration includes:
    - Secret key for session security
    - Database URI for SQLite
    - Upload settings for resume files
"""

import os


class Config:
    """
    Configuration class for Flask application.
    
    All settings are defined as class attributes.
    Can be extended for different environments (Development, Production, Testing).
    """
    
    # =========================================================================
    # SECURITY
    # =========================================================================
    # Secret key for signing session cookies and CSRF protection
    # In production, use a strong random key from environment variable
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'placement-portal-secret-key-2024'
    
    # =========================================================================
    # DATABASE
    # =========================================================================
    # SQLite database file location (relative to app root)
    # Format: sqlite:///relative_path or sqlite:////absolute_path
    SQLALCHEMY_DATABASE_URI = 'sqlite:///placement_portal.db'
    
    # Disable modification tracking (saves memory)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # =========================================================================
    # FILE UPLOADS
    # =========================================================================
    # Directory for storing uploaded files (resumes)
    # Uses absolute path relative to config.py location
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
    
    # Maximum file size for uploads (16 MB)
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
