"""
admin.py - Admin Routes
========================
Handles all administrative functions for the placement cell.

Admin Capabilities:
    - Dashboard with statistics
    - Manage companies (approve, reject, edit, delete, blacklist)
    - Manage students (edit, delete, blacklist)
    - Manage placement drives (approve, reject, edit, delete, close)
    - View all applications
    - Search functionality
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Admin, Company, Student, PlacementDrive, Application
from functools import wraps

# Create Blueprint for admin routes
admin_bp = Blueprint('admin', __name__)


# =============================================================================
# ACCESS CONTROL DECORATOR
# =============================================================================
def admin_required(f):
    """
    Decorator to restrict access to admin users only.
    
    Usage:
        @admin_bp.route('/some-route')
        @login_required
        @admin_required
        def some_function():
            ...
    
    Checks:
        1. User is authenticated
        2. User role is 'admin'
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function


# =============================================================================
# DASHBOARD
# =============================================================================
@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """
    Admin dashboard with key statistics and recent activity.
    
    Displays:
        - Total counts: students, companies, drives, applications
        - Pending approvals: companies and drives awaiting approval
        - Recent applications list
    """
    # Gather statistics
    total_students = Student.query.count()
    total_companies = Company.query.count()
    total_drives = PlacementDrive.query.count()
    total_applications = Application.query.count()
    
    # Count pending items requiring action
    pending_companies = Company.query.filter_by(approval_status='pending').count()
    pending_drives = PlacementDrive.query.filter_by(status='pending').count()
    
    # Get 5 most recent applications for activity feed
    recent_applications = Application.query.order_by(
        Application.application_date.desc()
    ).limit(5).all()
    
    return render_template('admin/dashboard.html',
                         total_students=total_students,
                         total_companies=total_companies,
                         total_drives=total_drives,
                         total_applications=total_applications,
                         pending_companies=pending_companies,
                         pending_drives=pending_drives,
                         recent_applications=recent_applications)


# =============================================================================
# COMPANY MANAGEMENT
# =============================================================================
@admin_bp.route('/companies')
@login_required
@admin_required
def companies():
    """
    List all companies with filtering and search.
    
    Query Parameters:
        - status: Filter by approval status (all, pending, approved, rejected)
        - search: Search by company name
    """
    # Get filter parameters from URL
    status_filter = request.args.get('status', 'all')
    search = request.args.get('search', '')
    
    # Build query
    query = Company.query
    
    # Apply status filter
    if status_filter != 'all':
        query = query.filter_by(approval_status=status_filter)
    
    # Apply search filter (case-insensitive)
    if search:
        query = query.filter(Company.company_name.ilike(f'%{search}%'))
    
    # Execute query, ordered by newest first
    companies = query.order_by(Company.created_at.desc()).all()
    
    return render_template('admin/companies.html', 
                         companies=companies, 
                         status_filter=status_filter, 
                         search=search)


@admin_bp.route('/company/<int:company_id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_company(company_id):
    """
    Approve a company registration.
    After approval, company can log in and create placement drives.
    """
    company = Company.query.get_or_404(company_id)
    company.approval_status = 'approved'
    db.session.commit()
    flash(f'Company "{company.company_name}" has been approved.', 'success')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/company/<int:company_id>/reject', methods=['POST'])
@login_required
@admin_required
def reject_company(company_id):
    """
    Reject a company registration.
    Rejected companies cannot log in.
    """
    company = Company.query.get_or_404(company_id)
    company.approval_status = 'rejected'
    db.session.commit()
    flash(f'Company "{company.company_name}" has been rejected.', 'warning')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/company/<int:company_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_company(company_id):
    """
    Edit company details.
    
    GET: Display edit form with current data
    POST: Update company information
    """
    company = Company.query.get_or_404(company_id)
    
    if request.method == 'POST':
        # Update company fields
        company.company_name = request.form.get('company_name')
        company.hr_contact = request.form.get('hr_contact')
        company.hr_email = request.form.get('hr_email')
        company.website = request.form.get('website')
        company.description = request.form.get('description')
        
        db.session.commit()
        flash(f'Company "{company.company_name}" has been updated.', 'success')
        return redirect(url_for('admin.companies'))
    
    return render_template('admin/edit_company.html', company=company)


@admin_bp.route('/company/<int:company_id>/blacklist', methods=['POST'])
@login_required
@admin_required
def blacklist_company(company_id):
    """
    Toggle company blacklist status.
    Blacklisted companies cannot log in.
    """
    company = Company.query.get_or_404(company_id)
    company.is_blacklisted = not company.is_blacklisted  # Toggle
    db.session.commit()
    status = 'blacklisted' if company.is_blacklisted else 'unblacklisted'
    flash(f'Company "{company.company_name}" has been {status}.', 'info')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/company/<int:company_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_company(company_id):
    """
    Permanently delete a company.
    Warning: This also deletes all associated placement drives and applications.
    """
    company = Company.query.get_or_404(company_id)
    company_name = company.company_name
    db.session.delete(company)  # Cascade deletes related records
    db.session.commit()
    flash(f'Company "{company_name}" has been deleted.', 'danger')
    return redirect(url_for('admin.companies'))


# =============================================================================
# STUDENT MANAGEMENT
# =============================================================================
@admin_bp.route('/students')
@login_required
@admin_required
def students():
    """
    List all students with search functionality.
    
    Query Parameters:
        - search: Search by name, roll number, email, or phone
    """
    search = request.args.get('search', '')
    
    query = Student.query
    
    # Apply search filter across multiple fields
    if search:
        query = query.filter(
            db.or_(
                Student.name.ilike(f'%{search}%'),
                Student.roll_number.ilike(f'%{search}%'),
                Student.email.ilike(f'%{search}%'),
                Student.phone.ilike(f'%{search}%')
            )
        )
    
    students = query.order_by(Student.created_at.desc()).all()
    return render_template('admin/students.html', students=students, search=search)


@admin_bp.route('/student/<int:student_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_student(student_id):
    """
    Edit student details.
    
    GET: Display edit form with current data
    POST: Update student information
    """
    student = Student.query.get_or_404(student_id)
    
    if request.method == 'POST':
        # Update student fields
        student.name = request.form.get('name')
        student.roll_number = request.form.get('roll_number')
        student.phone = request.form.get('phone')
        student.branch = request.form.get('branch')
        student.cgpa = float(request.form.get('cgpa') or 0)
        student.graduation_year = int(request.form.get('graduation_year') or 0)
        
        db.session.commit()
        flash(f'Student "{student.name}" has been updated.', 'success')
        return redirect(url_for('admin.students'))
    
    return render_template('admin/edit_student.html', student=student)


@admin_bp.route('/student/<int:student_id>/blacklist', methods=['POST'])
@login_required
@admin_required
def blacklist_student(student_id):
    """
    Toggle student blacklist status.
    Blacklisted students cannot log in or apply for drives.
    """
    student = Student.query.get_or_404(student_id)
    student.is_blacklisted = not student.is_blacklisted  # Toggle
    db.session.commit()
    status = 'blacklisted' if student.is_blacklisted else 'unblacklisted'
    flash(f'Student "{student.name}" has been {status}.', 'info')
    return redirect(url_for('admin.students'))


@admin_bp.route('/student/<int:student_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_student(student_id):
    """
    Permanently delete a student.
    Warning: This also deletes all their applications.
    """
    student = Student.query.get_or_404(student_id)
    student_name = student.name
    db.session.delete(student)
    db.session.commit()
    flash(f'Student "{student_name}" has been deleted.', 'danger')
    return redirect(url_for('admin.students'))


# =============================================================================
# PLACEMENT DRIVE MANAGEMENT
# =============================================================================
@admin_bp.route('/drives')
@login_required
@admin_required
def drives():
    """
    List all placement drives with status filtering.
    
    Query Parameters:
        - status: Filter by status (all, pending, approved, rejected, closed)
    """
    status_filter = request.args.get('status', 'all')
    
    query = PlacementDrive.query
    
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    drives = query.order_by(PlacementDrive.created_at.desc()).all()
    return render_template('admin/drives.html', drives=drives, status_filter=status_filter)


@admin_bp.route('/drive/<int:drive_id>/approve', methods=['POST'])
@login_required
@admin_required
def approve_drive(drive_id):
    """
    Approve a placement drive.
    Approved drives become visible to students who can then apply.
    """
    drive = PlacementDrive.query.get_or_404(drive_id)
    drive.status = 'approved'
    db.session.commit()
    flash(f'Placement drive "{drive.job_title}" has been approved.', 'success')
    return redirect(url_for('admin.drives'))


@admin_bp.route('/drive/<int:drive_id>/reject', methods=['POST'])
@login_required
@admin_required
def reject_drive(drive_id):
    """
    Reject a placement drive.
    Rejected drives are not visible to students.
    """
    drive = PlacementDrive.query.get_or_404(drive_id)
    drive.status = 'rejected'
    db.session.commit()
    flash(f'Placement drive "{drive.job_title}" has been rejected.', 'warning')
    return redirect(url_for('admin.drives'))


@admin_bp.route('/drive/<int:drive_id>/close', methods=['POST'])
@login_required
@admin_required
def close_drive(drive_id):
    """
    Close a placement drive.
    Closed drives no longer accept applications.
    """
    drive = PlacementDrive.query.get_or_404(drive_id)
    drive.status = 'closed'
    db.session.commit()
    flash(f'Placement drive "{drive.job_title}" has been closed.', 'info')
    return redirect(url_for('admin.drives'))


@admin_bp.route('/drive/<int:drive_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_drive(drive_id):
    """
    Edit placement drive details.
    
    GET: Display edit form with current data
    POST: Update drive information
    """
    drive = PlacementDrive.query.get_or_404(drive_id)
    
    if request.method == 'POST':
        # Update drive fields
        drive.job_title = request.form.get('job_title')
        drive.job_description = request.form.get('job_description')
        drive.eligibility_criteria = request.form.get('eligibility_criteria')
        drive.min_cgpa = float(request.form.get('min_cgpa') or 0)
        drive.package = request.form.get('package')
        drive.location = request.form.get('location')
        
        # Parse and update deadline
        from datetime import datetime
        deadline = request.form.get('application_deadline')
        if deadline:
            drive.application_deadline = datetime.strptime(deadline, '%Y-%m-%d')
        
        db.session.commit()
        flash(f'Placement drive "{drive.job_title}" has been updated.', 'success')
        return redirect(url_for('admin.drives'))
    
    return render_template('admin/edit_drive.html', drive=drive)


@admin_bp.route('/drive/<int:drive_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_drive(drive_id):
    """
    Permanently delete a placement drive.
    Warning: This also deletes all associated applications.
    """
    drive = PlacementDrive.query.get_or_404(drive_id)
    job_title = drive.job_title
    db.session.delete(drive)
    db.session.commit()
    flash(f'Placement drive "{job_title}" has been deleted.', 'danger')
    return redirect(url_for('admin.drives'))


# =============================================================================
# APPLICATION VIEWING
# =============================================================================
@admin_bp.route('/applications')
@login_required
@admin_required
def applications():
    """
    View all applications across all drives.
    
    Query Parameters:
        - status: Filter by application status (all, applied, shortlisted, selected, rejected)
    """
    status_filter = request.args.get('status', 'all')
    
    query = Application.query
    
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)
    
    # Order by most recent first
    applications = query.order_by(Application.application_date.desc()).all()
    
    return render_template('admin/applications.html', 
                         applications=applications, 
                         status_filter=status_filter)
