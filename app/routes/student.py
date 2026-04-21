"""
student.py - Student Routes
============================
Handles all student-related functions after login.

Student Capabilities:
    - Dashboard with available drives and applications
    - Profile management with resume upload
    - Browse approved placement drives
    - Apply for drives (with eligibility checks)
    - Track application status
    - View placement history

Note: All routes require student_required decorator which checks:
    1. User is authenticated
    2. User role is 'student'
    3. Student is not blacklisted
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app import db
from app.models import PlacementDrive, Application
from werkzeug.utils import secure_filename
from datetime import datetime
from functools import wraps
import os

# Create Blueprint for student routes
student_bp = Blueprint('student', __name__)

# Allowed file extensions for resume upload
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}


def allowed_file(filename):
    """
    Check if uploaded file has allowed extension.
    
    Args:
        filename: Name of uploaded file
    
    Returns:
        True if extension is allowed, False otherwise
    """
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# =============================================================================
# ACCESS CONTROL DECORATOR
# =============================================================================
def student_required(f):
    """
    Decorator to restrict access to non-blacklisted students only.
    
    Checks:
        1. User is authenticated
        2. User role is 'student'
        3. Student is not blacklisted
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'student':
            flash('Access denied. Student account required.', 'danger')
            return redirect(url_for('main.index'))
        if current_user.is_blacklisted:
            flash('Your account has been blacklisted.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function


# =============================================================================
# DASHBOARD
# =============================================================================
@student_bp.route('/dashboard')
@login_required
@student_required
def dashboard():
    """
    Student dashboard with available drives and recent applications.
    
    Displays:
        - Available placement drives (approved status)
        - Applied drives count
        - Current CGPA
        - Recent applications with status
    """
    # Get all approved placement drives (as per requirements)
    approved_drives = PlacementDrive.query.filter_by(status='approved')\
        .order_by(PlacementDrive.application_deadline.desc()).all()
    
    # Get student's applications, ordered by most recent
    my_applications = Application.query.filter_by(student_id=current_user.id)\
        .order_by(Application.application_date.desc()).all()
    
    # Create list of drive IDs student has already applied to
    # Used to show "Applied" badge instead of "Apply" button
    applied_drive_ids = [app.drive_id for app in my_applications]
    
    return render_template('student/dashboard.html',
                         student=current_user,
                         approved_drives=approved_drives,
                         my_applications=my_applications,
                         applied_drive_ids=applied_drive_ids)


# =============================================================================
# PROFILE MANAGEMENT
# =============================================================================
@student_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@student_required
def profile():
    """
    View and update student profile.
    
    GET: Display current profile
    POST: Update profile and optionally upload resume
    
    Resume Upload:
        - Allowed formats: PDF, DOC, DOCX
        - File saved to UPLOAD_FOLDER with student ID prefix
    """
    if request.method == 'POST':
        # Update profile fields
        current_user.name = request.form.get('name')
        current_user.phone = request.form.get('phone')
        current_user.branch = request.form.get('branch')
        current_user.cgpa = float(request.form.get('cgpa') or 0)
        current_user.graduation_year = int(request.form.get('graduation_year') or 0)
        
        # Handle resume upload
        if 'resume' in request.files:
            file = request.files['resume']
            if file and file.filename and allowed_file(file.filename):
                # Create secure filename with student ID prefix
                filename = secure_filename(f"{current_user.id}_{file.filename}")
                filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                current_user.resume_path = filename
        
        db.session.commit()
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('student.profile'))
    
    return render_template('student/profile.html', student=current_user)


# =============================================================================
# BROWSE PLACEMENT DRIVES
# =============================================================================
@student_bp.route('/drives')
@login_required
@student_required
def drives():
    """
    Browse all approved placement drives.
    
    Shows all approved drives (including expired ones for reference).
    Marks drives that student has already applied to.
    """
    # Get all approved drives, ordered by deadline (newest first)
    drives = PlacementDrive.query.filter_by(status='approved')\
        .order_by(PlacementDrive.application_deadline.desc()).all()
    
    # Create dictionary of student's applications for quick lookup
    # Key: drive_id, Value: Application object
    my_applications = {app.drive_id: app for app in 
                      Application.query.filter_by(student_id=current_user.id).all()}
    
    return render_template('student/drives.html', 
                         drives=drives, my_applications=my_applications)


@student_bp.route('/drives/<int:drive_id>')
@login_required
@student_required
def drive_detail(drive_id):
    """
    View detailed information about a specific placement drive.
    
    Shows:
        - Full job description and requirements
        - Eligibility criteria
        - Application form (if eligible and not already applied)
        - Application status (if already applied)
    """
    drive = PlacementDrive.query.get_or_404(drive_id)
    
    # Only show approved drives
    if drive.status != 'approved':
        flash('This drive is not available.', 'warning')
        return redirect(url_for('student.drives'))
    
    # Check if student has already applied
    existing_application = Application.query.filter_by(
        student_id=current_user.id, drive_id=drive_id).first()
    
    return render_template('student/drive_detail.html', 
                         drive=drive, application=existing_application)


# =============================================================================
# APPLY FOR PLACEMENT DRIVE
# =============================================================================
@student_bp.route('/drives/<int:drive_id>/apply', methods=['POST'])
@login_required
@student_required
def apply_drive(drive_id):
    """
    Apply for a placement drive.
    
    Validation checks:
        1. Drive is approved and open
        2. Deadline has not passed
        3. Student hasn't already applied (prevent duplicates)
        4. Student meets CGPA requirement
    
    On success, creates Application with status 'applied'.
    """
    drive = PlacementDrive.query.get_or_404(drive_id)
    
    # Check 1: Drive must be approved
    if drive.status != 'approved':
        flash('This drive is not accepting applications.', 'warning')
        return redirect(url_for('student.drives'))
    
    # Check 2: Deadline must not have passed
    if drive.application_deadline < datetime.utcnow():
        flash('Application deadline has passed.', 'warning')
        return redirect(url_for('student.drives'))
    
    # Check 3: Prevent duplicate applications
    existing = Application.query.filter_by(
        student_id=current_user.id, drive_id=drive_id).first()
    
    if existing:
        flash('You have already applied for this drive.', 'info')
        return redirect(url_for('student.drives'))
    
    # Check 4: CGPA eligibility
    if drive.min_cgpa and current_user.cgpa and current_user.cgpa < drive.min_cgpa:
        flash(f'You do not meet the minimum CGPA requirement ({drive.min_cgpa}).', 'warning')
        return redirect(url_for('student.drives'))
    
    # All checks passed - create application
    application = Application(
        student_id=current_user.id,
        drive_id=drive_id,
        status='applied'  # Initial status
    )
    
    db.session.add(application)
    db.session.commit()
    
    flash('Application submitted successfully!', 'success')
    return redirect(url_for('student.applications'))


# =============================================================================
# TRACK APPLICATIONS
# =============================================================================
@student_bp.route('/applications')
@login_required
@student_required
def applications():
    """
    View all applications submitted by the student.
    
    Shows current status of each application:
        - Applied: Waiting for company review
        - Shortlisted: Passed initial screening
        - Selected: Offered the position
        - Rejected: Not selected
    """
    applications = Application.query.filter_by(student_id=current_user.id)\
        .order_by(Application.application_date.desc()).all()
    
    return render_template('student/applications.html', applications=applications)


@student_bp.route('/history')
@login_required
@student_required
def history():
    """
    View complete placement history.
    
    Similar to applications but intended for historical reference,
    including applications to closed drives.
    """
    applications = Application.query.filter_by(student_id=current_user.id)\
        .order_by(Application.application_date.desc()).all()
    
    return render_template('student/history.html', applications=applications)
