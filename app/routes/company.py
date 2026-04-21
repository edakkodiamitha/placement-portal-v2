"""
company.py - Company Routes
============================
Handles all company-related functions after login.

Company Capabilities:
    - Dashboard with statistics
    - Profile management
    - Create, edit, delete, close placement drives
    - View and manage applications (shortlist, select, reject)

Note: All routes require company_required decorator which checks:
    1. User is authenticated
    2. User role is 'company'
    3. Company is approved by admin
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import PlacementDrive, Application, Student
from datetime import datetime
from functools import wraps

# Create Blueprint for company routes
company_bp = Blueprint('company', __name__)


# =============================================================================
# ACCESS CONTROL DECORATOR
# =============================================================================
def company_required(f):
    """
    Decorator to restrict access to approved company users only.
    
    Checks:
        1. User is authenticated
        2. User role is 'company'
        3. Company account is approved (not pending/rejected)
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'company':
            flash('Access denied. Company account required.', 'danger')
            return redirect(url_for('main.index'))
        if not current_user.is_approved:
            flash('Your company account is not approved yet.', 'warning')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function


# =============================================================================
# DASHBOARD
# =============================================================================
@company_bp.route('/dashboard')
@login_required
@company_required
def dashboard():
    """
    Company dashboard with key metrics.
    
    Displays:
        - Total drives created
        - Approved drives count
        - Total applications received
        - Recent drives list
    """
    # Get all drives for this company
    drives = PlacementDrive.query.filter_by(company_id=current_user.id).all()
    
    # Calculate statistics
    total_drives = len(drives)
    approved_drives = len([d for d in drives if d.status == 'approved'])
    total_applications = sum(d.application_count for d in drives)
    
    return render_template('company/dashboard.html',
                         company=current_user,
                         drives=drives,
                         total_drives=total_drives,
                         approved_drives=approved_drives,
                         total_applications=total_applications)


# =============================================================================
# PROFILE MANAGEMENT
# =============================================================================
@company_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@company_required
def profile():
    """
    View and update company profile.
    
    GET: Display current profile
    POST: Update profile information
    """
    if request.method == 'POST':
        # Update company profile
        current_user.company_name = request.form.get('company_name')
        current_user.hr_contact = request.form.get('hr_contact')
        current_user.hr_email = request.form.get('hr_email')
        current_user.website = request.form.get('website')
        current_user.description = request.form.get('description')
        
        db.session.commit()
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('company.profile'))
    
    return render_template('company/profile.html', company=current_user)


# =============================================================================
# PLACEMENT DRIVE MANAGEMENT
# =============================================================================
@company_bp.route('/drives')
@login_required
@company_required
def drives():
    """
    List all placement drives created by this company.
    """
    # Get drives for current company only
    drives = PlacementDrive.query.filter_by(company_id=current_user.id)\
        .order_by(PlacementDrive.created_at.desc()).all()
    return render_template('company/drives.html', drives=drives)


@company_bp.route('/drives/create', methods=['GET', 'POST'])
@login_required
@company_required
def create_drive():
    """
    Create a new placement drive.
    
    The drive will be in 'pending' status until admin approves it.
    
    GET: Display creation form
    POST: Create new drive
    """
    if request.method == 'POST':
        # Get form data
        job_title = request.form.get('job_title')
        job_description = request.form.get('job_description')
        eligibility_criteria = request.form.get('eligibility_criteria')
        min_cgpa = request.form.get('min_cgpa')
        package = request.form.get('package')
        location = request.form.get('location')
        deadline = request.form.get('application_deadline')
        
        # Create new placement drive
        drive = PlacementDrive(
            company_id=current_user.id,  # Link to current company
            job_title=job_title,
            job_description=job_description,
            eligibility_criteria=eligibility_criteria,
            min_cgpa=float(min_cgpa) if min_cgpa else 0.0,
            package=package,
            location=location,
            application_deadline=datetime.strptime(deadline, '%Y-%m-%d'),
            status='pending'  # Awaiting admin approval
        )
        
        db.session.add(drive)
        db.session.commit()
        
        flash('Placement drive created successfully. Waiting for admin approval.', 'success')
        return redirect(url_for('company.drives'))
    
    return render_template('company/create_drive.html')


@company_bp.route('/drives/<int:drive_id>/edit', methods=['GET', 'POST'])
@login_required
@company_required
def edit_drive(drive_id):
    """
    Edit an existing placement drive.
    
    Security: Only the company that created the drive can edit it.
    """
    drive = PlacementDrive.query.get_or_404(drive_id)
    
    # Verify ownership
    if drive.company_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('company.drives'))
    
    if request.method == 'POST':
        # Update drive fields
        drive.job_title = request.form.get('job_title')
        drive.job_description = request.form.get('job_description')
        drive.eligibility_criteria = request.form.get('eligibility_criteria')
        drive.min_cgpa = float(request.form.get('min_cgpa') or 0)
        drive.package = request.form.get('package')
        drive.location = request.form.get('location')
        drive.application_deadline = datetime.strptime(
            request.form.get('application_deadline'), '%Y-%m-%d')
        
        db.session.commit()
        flash('Placement drive updated successfully.', 'success')
        return redirect(url_for('company.drives'))
    
    return render_template('company/edit_drive.html', drive=drive)


@company_bp.route('/drives/<int:drive_id>/delete', methods=['POST'])
@login_required
@company_required
def delete_drive(drive_id):
    """
    Delete a placement drive.
    
    Security: Only the company that created the drive can delete it.
    Warning: Also deletes all associated applications.
    """
    drive = PlacementDrive.query.get_or_404(drive_id)
    
    # Verify ownership
    if drive.company_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('company.drives'))
    
    db.session.delete(drive)
    db.session.commit()
    flash('Placement drive deleted successfully.', 'success')
    return redirect(url_for('company.drives'))


@company_bp.route('/drives/<int:drive_id>/close', methods=['POST'])
@login_required
@company_required
def close_drive(drive_id):
    """
    Close a placement drive.
    
    Closed drives no longer accept new applications.
    Useful after recruitment is complete.
    """
    drive = PlacementDrive.query.get_or_404(drive_id)
    
    # Verify ownership
    if drive.company_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('company.drives'))
    
    drive.status = 'closed'
    db.session.commit()
    flash('Placement drive closed successfully.', 'info')
    return redirect(url_for('company.drives'))


# =============================================================================
# APPLICATION MANAGEMENT
# =============================================================================
@company_bp.route('/drives/<int:drive_id>/applications')
@login_required
@company_required
def drive_applications(drive_id):
    """
    View all applications for a specific placement drive.
    
    Displays student details and application status for review.
    """
    drive = PlacementDrive.query.get_or_404(drive_id)
    
    # Verify ownership
    if drive.company_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('company.drives'))
    
    # Get all applications for this drive, ordered by date
    applications = Application.query.filter_by(drive_id=drive_id)\
        .order_by(Application.application_date.desc()).all()
    
    return render_template('company/applications.html', 
                         drive=drive, applications=applications)


@company_bp.route('/applications/<int:app_id>/shortlist', methods=['POST'])
@login_required
@company_required
def shortlist_application(app_id):
    """
    Shortlist a student application.
    
    Status change: applied → shortlisted
    Shortlisted students proceed to next round.
    """
    application = Application.query.get_or_404(app_id)
    drive = PlacementDrive.query.get(application.drive_id)
    
    # Verify ownership of the drive
    if drive.company_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('company.drives'))
    
    application.status = 'shortlisted'
    db.session.commit()
    flash(f'Student shortlisted successfully.', 'success')
    return redirect(url_for('company.drive_applications', drive_id=drive.id))


@company_bp.route('/applications/<int:app_id>/select', methods=['POST'])
@login_required
@company_required
def select_application(app_id):
    """
    Select a student (final selection).
    
    Status change: applied/shortlisted → selected
    Selected students are offered the position.
    """
    application = Application.query.get_or_404(app_id)
    drive = PlacementDrive.query.get(application.drive_id)
    
    # Verify ownership of the drive
    if drive.company_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('company.drives'))
    
    application.status = 'selected'
    db.session.commit()
    flash(f'Student selected successfully.', 'success')
    return redirect(url_for('company.drive_applications', drive_id=drive.id))


@company_bp.route('/applications/<int:app_id>/reject', methods=['POST'])
@login_required
@company_required
def reject_application(app_id):
    """
    Reject a student application.
    
    Status change: any → rejected
    """
    application = Application.query.get_or_404(app_id)
    drive = PlacementDrive.query.get(application.drive_id)
    
    # Verify ownership of the drive
    if drive.company_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('company.drives'))
    
    application.status = 'rejected'
    db.session.commit()
    flash(f'Application rejected.', 'warning')
    return redirect(url_for('company.drive_applications', drive_id=drive.id))
