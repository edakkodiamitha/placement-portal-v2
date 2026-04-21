"""
auth.py - Authentication Routes
================================
Handles user authentication: login, logout, and registration.

Routes:
    - /auth/login: Login for all user types
    - /auth/register/company: Company registration (requires admin approval)
    - /auth/register/student: Student registration (immediate access)
    - /auth/logout: Logout current user
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user, login_required
from app import db
from app.models import Admin, Company, Student

# Create Blueprint for auth routes
auth_bp = Blueprint('auth', __name__)


# =============================================================================
# LOGIN ROUTE
# =============================================================================
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    Handle user login for all roles (admin, company, student).
    
    GET: Display login form
    POST: Validate credentials and log in user
    
    The form includes a role selector to determine which table to query.
    """
    # Redirect if already logged in
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        # Get form data
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')  # admin, company, or student
        
        user = None
        
        # Query appropriate table based on selected role
        if role == 'admin':
            user = Admin.query.filter_by(username=username).first()
            
        elif role == 'company':
            user = Company.query.filter_by(username=username).first()
            # Additional checks for company users
            if user and user.is_blacklisted:
                flash('Your account has been blacklisted. Please contact admin.', 'danger')
                return redirect(url_for('auth.login'))
            if user and user.approval_status != 'approved':
                flash('Your account is pending approval or has been rejected.', 'warning')
                return redirect(url_for('auth.login'))
                
        elif role == 'student':
            user = Student.query.filter_by(username=username).first()
            # Check if student is blacklisted
            if user and user.is_blacklisted:
                flash('Your account has been blacklisted. Please contact admin.', 'danger')
                return redirect(url_for('auth.login'))
        
        # Verify password and log in
        if user and user.check_password(password):
            login_user(user)  # Create session
            flash(f'Welcome back, {username}!', 'success')
            
            # Redirect to originally requested page, or home
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('main.index'))
        else:
            flash('Invalid username or password.', 'danger')
    
    return render_template('auth/login.html')


# =============================================================================
# COMPANY REGISTRATION
# =============================================================================
@auth_bp.route('/register/company', methods=['GET', 'POST'])
def register_company():
    """
    Handle company registration.
    
    After registration, company must wait for admin approval
    before they can log in and create placement drives.
    
    GET: Display registration form
    POST: Create new company account (status: pending)
    """
    # Redirect if already logged in
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        # Get form data
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        company_name = request.form.get('company_name')
        hr_contact = request.form.get('hr_contact')
        hr_email = request.form.get('hr_email')
        website = request.form.get('website')
        description = request.form.get('description')
        
        # Check for existing username
        if Company.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return redirect(url_for('auth.register_company'))
        
        # Check for existing email
        if Company.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return redirect(url_for('auth.register_company'))
        
        # Create new company (pending approval)
        company = Company(
            username=username,
            email=email,
            company_name=company_name,
            hr_contact=hr_contact,
            hr_email=hr_email,
            website=website,
            description=description,
            approval_status='pending'  # Requires admin approval
        )
        company.set_password(password)  # Hash password
        
        # Save to database
        db.session.add(company)
        db.session.commit()
        
        flash('Registration successful! Please wait for admin approval.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register_company.html')


# =============================================================================
# STUDENT REGISTRATION
# =============================================================================
@auth_bp.route('/register/student', methods=['GET', 'POST'])
def register_student():
    """
    Handle student registration.
    
    Students can immediately access the system after registration
    (no approval required).
    
    GET: Display registration form
    POST: Create new student account
    """
    # Redirect if already logged in
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        # Get form data
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        name = request.form.get('name')
        roll_number = request.form.get('roll_number')
        phone = request.form.get('phone')
        branch = request.form.get('branch')
        cgpa = request.form.get('cgpa')
        graduation_year = request.form.get('graduation_year')
        
        # Validate unique constraints
        if Student.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return redirect(url_for('auth.register_student'))
        
        if Student.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return redirect(url_for('auth.register_student'))
        
        if roll_number and Student.query.filter_by(roll_number=roll_number).first():
            flash('Roll number already registered.', 'danger')
            return redirect(url_for('auth.register_student'))
        
        # Create new student
        student = Student(
            username=username,
            email=email,
            name=name,
            roll_number=roll_number,
            phone=phone,
            branch=branch,
            cgpa=float(cgpa) if cgpa else None,
            graduation_year=int(graduation_year) if graduation_year else None
        )
        student.set_password(password)  # Hash password
        
        # Save to database
        db.session.add(student)
        db.session.commit()
        
        flash('Registration successful! You can now login.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register_student.html')


# =============================================================================
# LOGOUT ROUTE
# =============================================================================
@auth_bp.route('/logout')
@login_required  # Must be logged in to logout
def logout():
    """
    Log out the current user and clear session.
    """
    logout_user()  # Clear session
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.index'))
