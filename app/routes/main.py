"""
main.py - Main/Public Routes
=============================
Handles the home page and public routes.

Routes:
    - /: Landing page (redirects logged-in users to their dashboard)
"""

from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user

# Create Blueprint for main routes (no URL prefix)
main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    """
    Home page / Landing page.
    
    Behavior:
        - If user is logged in: Redirect to role-specific dashboard
        - If not logged in: Show landing page with login/register options
    """
    if current_user.is_authenticated:
        # Redirect to appropriate dashboard based on user role
        if current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif current_user.role == 'company':
            return redirect(url_for('company.dashboard'))
        elif current_user.role == 'student':
            return redirect(url_for('student.dashboard'))
    
    # Show landing page for non-authenticated users
    return render_template('index.html')
