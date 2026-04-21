"""
run.py - Application Entry Point
=================================
This is the main file to run the Flask application.

Usage:
    python run.py

What it does:
    1. Creates the Flask application using the factory
    2. Creates all database tables (if they don't exist)
    3. Creates default admin user (if not exists)
    4. Starts the development server on port 5000
"""

from app import create_app, db
from app.models import Admin

# =============================================================================
# CREATE APPLICATION
# =============================================================================
# Use the application factory to create Flask app instance
app = create_app()

# =============================================================================
# DATABASE INITIALIZATION
# =============================================================================
# This block runs when the script is executed
with app.app_context():
    # Create all database tables based on models
    # Safe to run multiple times - only creates tables that don't exist
    db.create_all()
    
    # =========================================================================
    # CREATE DEFAULT ADMIN
    # =========================================================================
    # Check if admin user exists
    if not Admin.query.filter_by(username='admin').first():
        # Create default admin account
        admin = Admin(
            username='admin',
            email='admin@placement.edu',
            name='Placement Admin'
        )
        admin.set_password('admin123')  # Default password (change in production!)
        
        # Save to database
        db.session.add(admin)
        db.session.commit()
        
        print("Default admin created: username='admin', password='admin123'")

# =============================================================================
# RUN SERVER
# =============================================================================
if __name__ == '__main__':
    # Start Flask development server
    # debug=True: Auto-reload on code changes, detailed error pages
    # port=5000: Default Flask port
    app.run(debug=True, port=5000)
