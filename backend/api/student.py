"""
Student API
===========
Profile, drive browsing, and applications
"""

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from functools import wraps
from datetime import datetime
from werkzeug.utils import secure_filename
import os
from extensions import db, cache
from models import User, StudentProfile, PlacementDrive, Application

student_bp = Blueprint('student', __name__)

ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def student_required(fn):
    """Decorator to require student role"""
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        identity = get_jwt_identity()
        if identity['role'] != 'student':
            return jsonify({'error': 'Student access required'}), 403
        
        user = User.query.get(identity['id'])
        if not user or user.is_blacklisted:
            return jsonify({'error': 'Account blacklisted'}), 403
        
        return fn(*args, **kwargs)
    return wrapper


@student_bp.route('/dashboard', methods=['GET'])
@student_required
def dashboard():
    """Get student dashboard"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.student_profile
    
    if not profile:
        return jsonify({'error': 'Profile not found'}), 404
    
    # Get student's applications
    applications = Application.query.filter_by(student_id=profile.id).all()
    
    # Get open drives (approved and not past deadline)
    open_drives = PlacementDrive.query.filter(
        PlacementDrive.status == 'approved',
        PlacementDrive.application_deadline > datetime.utcnow()
    ).count()
    
    # Get eligible drives based on CGPA
    eligible_drives = PlacementDrive.query.filter(
        PlacementDrive.status == 'approved',
        PlacementDrive.application_deadline > datetime.utcnow(),
        PlacementDrive.min_cgpa <= (profile.cgpa or 0)
    ).count()
    
    stats = {
        'total_applications': len(applications),
        'pending': len([a for a in applications if a.status == 'applied']),
        'shortlisted': len([a for a in applications if a.status == 'shortlisted']),
        'selected': len([a for a in applications if a.status == 'selected']),
        'rejected': len([a for a in applications if a.status == 'rejected']),
        'open_drives': open_drives,
        'eligible_drives': eligible_drives
    }
    
    recent_applications = Application.query.filter_by(student_id=profile.id)\
        .order_by(Application.application_date.desc()).limit(5).all()
    
    return jsonify({
        'profile': profile.to_dict(),
        'stats': stats,
        'recent_applications': [a.to_dict(include_details=True) for a in recent_applications]
    })


@student_bp.route('/profile', methods=['GET'])
@student_required
def get_profile():
    """Get student profile"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    return jsonify({'user': user.to_dict()})


@student_bp.route('/profile', methods=['PUT'])
@student_required
def update_profile():
    """Update student profile"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.student_profile
    data = request.get_json()
    
    updateable = ['name', 'phone', 'branch', 'cgpa', 'graduation_year', 'skills']
    
    for field in updateable:
        if field in data:
            setattr(profile, field, data[field])
    
    db.session.commit()
    return jsonify({'message': 'Profile updated', 'profile': profile.to_dict()})


@student_bp.route('/resume', methods=['POST'])
@student_required
def upload_resume():
    """Upload resume file"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.student_profile
    
    if 'resume' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['resume']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Allowed: PDF, DOC, DOCX'}), 400
    
    filename = secure_filename(f"{profile.roll_number}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
    
    # Delete old resume if exists
    if profile.resume_path and os.path.exists(profile.resume_path):
        os.remove(profile.resume_path)
    
    file.save(filepath)
    profile.resume_path = filepath
    db.session.commit()
    
    return jsonify({'message': 'Resume uploaded', 'path': filename})


# ============ Drives ============

@student_bp.route('/drives', methods=['GET'])
@student_required
def list_drives():
    """List approved placement drives"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.student_profile
    
    # Filters
    search = request.args.get('search')
    branch = request.args.get('branch')
    min_package = request.args.get('min_package')
    eligible_only = request.args.get('eligible_only', 'false').lower() == 'true'
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = PlacementDrive.query.filter(
        PlacementDrive.status == 'approved',
        PlacementDrive.application_deadline > datetime.utcnow()
    )
    
    if search:
        query = query.filter(
            db.or_(
                PlacementDrive.job_title.ilike(f'%{search}%'),
                PlacementDrive.job_description.ilike(f'%{search}%')
            )
        )
    
    if branch:
        query = query.filter(PlacementDrive.eligible_branches.ilike(f'%{branch}%'))
    
    if eligible_only and profile.cgpa:
        query = query.filter(PlacementDrive.min_cgpa <= profile.cgpa)
    
    pagination = query.order_by(PlacementDrive.application_deadline.asc()).paginate(page=page, per_page=per_page)
    
    # Check if student already applied
    applied_drive_ids = [a.drive_id for a in Application.query.filter_by(student_id=profile.id).all()]
    
    drives = []
    for drive in pagination.items:
        d = drive.to_dict(include_company=True)
        d['has_applied'] = drive.id in applied_drive_ids
        d['is_eligible'] = (profile.cgpa or 0) >= drive.min_cgpa
        drives.append(d)
    
    return jsonify({
        'drives': drives,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page
    })


@student_bp.route('/drives/<int:drive_id>', methods=['GET'])
@student_required
def get_drive(drive_id):
    """Get drive details"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.student_profile
    
    drive = PlacementDrive.query.filter_by(id=drive_id, status='approved').first_or_404()
    
    # Check if already applied
    application = Application.query.filter_by(student_id=profile.id, drive_id=drive_id).first()
    
    data = drive.to_dict(include_company=True)
    data['has_applied'] = application is not None
    data['application'] = application.to_dict() if application else None
    data['is_eligible'] = (profile.cgpa or 0) >= drive.min_cgpa
    
    return jsonify({'drive': data})


@student_bp.route('/drives/<int:drive_id>/apply', methods=['POST'])
@student_required
def apply_to_drive(drive_id):
    """Apply to a placement drive"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.student_profile
    
    drive = PlacementDrive.query.filter_by(id=drive_id, status='approved').first_or_404()
    
    # Check deadline
    if drive.application_deadline < datetime.utcnow():
        return jsonify({'error': 'Application deadline has passed'}), 400
    
    # Check eligibility
    if (profile.cgpa or 0) < drive.min_cgpa:
        return jsonify({'error': f'Minimum CGPA required: {drive.min_cgpa}'}), 400
    
    # Check if already applied
    existing = Application.query.filter_by(student_id=profile.id, drive_id=drive_id).first()
    if existing:
        return jsonify({'error': 'Already applied to this drive'}), 409
    
    # Check if resume uploaded
    if not profile.resume_path:
        return jsonify({'error': 'Please upload your resume first'}), 400
    
    application = Application(
        student_id=profile.id,
        drive_id=drive_id,
        status='applied'
    )
    
    db.session.add(application)
    db.session.commit()
    
    return jsonify({
        'message': 'Application submitted successfully',
        'application': application.to_dict(include_details=True)
    }), 201


@student_bp.route('/drives/<int:drive_id>/withdraw', methods=['POST'])
@student_required
def withdraw_application(drive_id):
    """Withdraw application from a drive"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.student_profile
    
    application = Application.query.filter_by(student_id=profile.id, drive_id=drive_id).first_or_404()
    
    # Can only withdraw if still in 'applied' status
    if application.status != 'applied':
        return jsonify({'error': 'Cannot withdraw after shortlisting'}), 400
    
    db.session.delete(application)
    db.session.commit()
    
    return jsonify({'message': 'Application withdrawn'})


# ============ Applications ============

@student_bp.route('/applications', methods=['GET'])
@student_required
def list_applications():
    """List student's applications"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.student_profile
    
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = Application.query.filter_by(student_id=profile.id)
    
    if status:
        query = query.filter_by(status=status)
    
    pagination = query.order_by(Application.application_date.desc()).paginate(page=page, per_page=per_page)
    
    return jsonify({
        'applications': [a.to_dict(include_details=True) for a in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page
    })


@student_bp.route('/applications/<int:app_id>', methods=['GET'])
@student_required
def get_application(app_id):
    """Get application details"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.student_profile
    
    application = Application.query.filter_by(id=app_id, student_id=profile.id).first_or_404()
    
    return jsonify({'application': application.to_dict(include_details=True)})


# ============ Export ============

@student_bp.route('/export-applications', methods=['POST'])
@student_required
def export_applications():
    """Trigger async CSV export of applications"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.student_profile
    
    from jobs.exports import export_student_applications
    
    # Trigger async job
    task = export_student_applications.delay(profile.id, user.email)
    
    return jsonify({
        'message': 'Export started. You will be notified when ready.',
        'task_id': task.id
    })


# ============ History ============

@student_bp.route('/history', methods=['GET'])
@student_required
def placement_history():
    """Get complete placement history"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.student_profile
    
    applications = Application.query.filter_by(student_id=profile.id)\
        .order_by(Application.application_date.desc()).all()
    
    history = {
        'total': len(applications),
        'selected': [],
        'rejected': [],
        'pending': [],
        'shortlisted': []
    }
    
    for app in applications:
        app_data = app.to_dict(include_details=True)
        if app.status == 'selected':
            history['selected'].append(app_data)
        elif app.status == 'rejected':
            history['rejected'].append(app_data)
        elif app.status == 'shortlisted':
            history['shortlisted'].append(app_data)
        else:
            history['pending'].append(app_data)
    
    return jsonify({'history': history})
