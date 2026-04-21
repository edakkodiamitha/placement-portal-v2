"""
Company API
===========
Profile, drives, and application management
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from functools import wraps
from datetime import datetime
from extensions import db, cache
from models import User, CompanyProfile, StudentProfile, PlacementDrive, Application

company_bp = Blueprint('company', __name__)


def company_required(fn):
    """Decorator to require company role"""
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        identity = get_jwt_identity()
        if identity['role'] != 'company':
            return jsonify({'error': 'Company access required'}), 403
        
        user = User.query.get(identity['id'])
        if not user or not user.is_approved:
            return jsonify({'error': 'Account not approved'}), 403
        
        return fn(*args, **kwargs)
    return wrapper


@company_bp.route('/dashboard', methods=['GET'])
@company_required
def dashboard():
    """Get company dashboard statistics"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.company_profile
    
    if not profile:
        return jsonify({'error': 'Profile not found'}), 404
    
    drives = PlacementDrive.query.filter_by(company_id=profile.id).all()
    drive_ids = [d.id for d in drives]
    
    total_applications = Application.query.filter(Application.drive_id.in_(drive_ids)).count() if drive_ids else 0
    pending_applications = Application.query.filter(
        Application.drive_id.in_(drive_ids),
        Application.status == 'applied'
    ).count() if drive_ids else 0
    
    stats = {
        'total_drives': len(drives),
        'approved_drives': len([d for d in drives if d.status == 'approved']),
        'pending_drives': len([d for d in drives if d.status == 'pending']),
        'total_applications': total_applications,
        'pending_applications': pending_applications,
        'selected_candidates': Application.query.filter(
            Application.drive_id.in_(drive_ids),
            Application.status == 'selected'
        ).count() if drive_ids else 0
    }
    
    recent_applications = Application.query.filter(
        Application.drive_id.in_(drive_ids)
    ).order_by(Application.application_date.desc()).limit(10).all() if drive_ids else []
    
    return jsonify({
        'profile': profile.to_dict(),
        'stats': stats,
        'recent_applications': [a.to_dict(include_details=True) for a in recent_applications]
    })


@company_bp.route('/profile', methods=['GET'])
@company_required
def get_profile():
    """Get company profile"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    return jsonify({'profile': user.to_dict()})


@company_bp.route('/profile', methods=['PUT'])
@company_required
def update_profile():
    """Update company profile"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.company_profile
    data = request.get_json()
    
    # Update profile fields
    updateable = ['company_name', 'description', 'industry', 'website', 'logo_url',
                  'hr_name', 'hr_email', 'hr_phone', 'address', 'city',
                  'employee_count', 'founded_year']
    
    for field in updateable:
        if field in data:
            setattr(profile, field, data[field])
    
    db.session.commit()
    return jsonify({'message': 'Profile updated', 'profile': profile.to_dict()})


# ============ Drive Management ============

@company_bp.route('/drives', methods=['GET'])
@company_required
def list_drives():
    """List company's placement drives"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.company_profile
    
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = PlacementDrive.query.filter_by(company_id=profile.id)
    
    if status:
        query = query.filter_by(status=status)
    
    pagination = query.order_by(PlacementDrive.created_at.desc()).paginate(page=page, per_page=per_page)
    
    return jsonify({
        'drives': [d.to_dict() for d in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages
    })


@company_bp.route('/drives', methods=['POST'])
@company_required
def create_drive():
    """Create a new placement drive"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.company_profile
    data = request.get_json()
    
    required = ['job_title', 'job_description', 'application_deadline']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    try:
        deadline = datetime.fromisoformat(data['application_deadline'].replace('Z', '+00:00'))
    except ValueError:
        return jsonify({'error': 'Invalid deadline format'}), 400
    
    drive = PlacementDrive(
        company_id=profile.id,
        job_title=data['job_title'],
        job_description=data['job_description'],
        eligibility_criteria=data.get('eligibility_criteria'),
        eligible_branches=data.get('eligible_branches'),
        min_cgpa=data.get('min_cgpa', 0.0),
        graduation_year=data.get('graduation_year'),
        package=data.get('package'),
        location=data.get('location'),
        job_type=data.get('job_type', 'Full-time'),
        application_deadline=deadline,
        drive_date=datetime.fromisoformat(data['drive_date'].replace('Z', '+00:00')) if data.get('drive_date') else None,
        status='pending'  # Requires admin approval
    )
    
    db.session.add(drive)
    db.session.commit()
    
    return jsonify({
        'message': 'Drive created. Awaiting admin approval.',
        'drive': drive.to_dict()
    }), 201


@company_bp.route('/drives/<int:drive_id>', methods=['GET'])
@company_required
def get_drive(drive_id):
    """Get drive details with applications"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.company_profile
    
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=profile.id).first_or_404()
    applications = Application.query.filter_by(drive_id=drive_id).all()
    
    return jsonify({
        'drive': drive.to_dict(),
        'applications': [a.to_dict(include_details=True) for a in applications]
    })


@company_bp.route('/drives/<int:drive_id>', methods=['PUT'])
@company_required
def update_drive(drive_id):
    """Update a placement drive"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.company_profile
    
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=profile.id).first_or_404()
    data = request.get_json()
    
    # Can't edit approved drives (optional: allow some fields)
    if drive.status == 'approved':
        return jsonify({'error': 'Cannot edit approved drives'}), 400
    
    updateable = ['job_title', 'job_description', 'eligibility_criteria', 'eligible_branches',
                  'min_cgpa', 'graduation_year', 'package', 'location', 'job_type']
    
    for field in updateable:
        if field in data:
            setattr(drive, field, data[field])
    
    if 'application_deadline' in data:
        drive.application_deadline = datetime.fromisoformat(data['application_deadline'].replace('Z', '+00:00'))
    
    if 'drive_date' in data and data['drive_date']:
        drive.drive_date = datetime.fromisoformat(data['drive_date'].replace('Z', '+00:00'))
    
    db.session.commit()
    return jsonify({'message': 'Drive updated', 'drive': drive.to_dict()})


@company_bp.route('/drives/<int:drive_id>/close', methods=['POST'])
@company_required
def close_drive(drive_id):
    """Close a placement drive"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.company_profile
    
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=profile.id).first_or_404()
    drive.status = 'closed'
    db.session.commit()
    
    cache.delete('approved_drives')
    
    return jsonify({'message': 'Drive closed', 'drive': drive.to_dict()})


# ============ Application Management ============

@company_bp.route('/applications', methods=['GET'])
@company_required
def list_all_applications():
    """List all applications for company's drives"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.company_profile
    
    # Get all drives for this company
    drive_ids = [d.id for d in PlacementDrive.query.filter_by(company_id=profile.id).all()]
    
    if not drive_ids:
        return jsonify({
            'applications': [],
            'total': 0,
            'pages': 0,
            'current_page': 1
        })
    
    # Filters
    drive_id = request.args.get('drive_id', type=int)
    status = request.args.get('status')
    search = request.args.get('search')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = Application.query.filter(Application.drive_id.in_(drive_ids))
    
    if drive_id:
        query = query.filter_by(drive_id=drive_id)
    if status:
        query = query.filter_by(status=status)
    if search:
        query = query.join(Application.student).filter(
            StudentProfile.name.ilike(f'%{search}%')
        )
    
    pagination = query.order_by(Application.application_date.desc()).paginate(page=page, per_page=per_page)
    
    return jsonify({
        'applications': [a.to_dict(include_details=True) for a in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page
    })


@company_bp.route('/drives/<int:drive_id>/applications', methods=['GET'])
@company_required
def get_drive_applications(drive_id):
    """Get applications for a specific drive"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.company_profile
    
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=profile.id).first_or_404()
    
    status = request.args.get('status')
    query = Application.query.filter_by(drive_id=drive_id)
    
    if status:
        query = query.filter_by(status=status)
    
    applications = query.order_by(Application.application_date.desc()).all()
    
    return jsonify({
        'drive': drive.to_dict(),
        'applications': [a.to_dict(include_details=True) for a in applications]
    })


@company_bp.route('/applications/<int:app_id>/status', methods=['PUT'])
@company_required
def update_application_status(app_id):
    """Update application status (shortlist, select, reject)"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.company_profile
    
    application = Application.query.get_or_404(app_id)
    
    # Verify ownership
    drive = PlacementDrive.query.get(application.drive_id)
    if drive.company_id != profile.id:
        return jsonify({'error': 'Access denied'}), 403
    
    data = request.get_json()
    new_status = data.get('status')
    
    if new_status not in ['applied', 'shortlisted', 'selected', 'rejected']:
        return jsonify({'error': 'Invalid status'}), 400
    
    application.status = new_status
    application.remarks = data.get('remarks', application.remarks)
    
    if data.get('interview_date'):
        application.interview_date = datetime.fromisoformat(data['interview_date'].replace('Z', '+00:00'))
    
    db.session.commit()
    
    return jsonify({
        'message': f'Application {new_status}',
        'application': application.to_dict(include_details=True)
    })


@company_bp.route('/applications/bulk-update', methods=['POST'])
@company_required
def bulk_update_applications():
    """Bulk update application statuses"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    profile = user.company_profile
    
    data = request.get_json()
    app_ids = data.get('application_ids', [])
    new_status = data.get('status')
    
    if not app_ids or not new_status:
        return jsonify({'error': 'application_ids and status required'}), 400
    
    if new_status not in ['applied', 'shortlisted', 'selected', 'rejected']:
        return jsonify({'error': 'Invalid status'}), 400
    
    # Verify ownership for all applications
    applications = Application.query.filter(Application.id.in_(app_ids)).all()
    
    for app in applications:
        drive = PlacementDrive.query.get(app.drive_id)
        if drive.company_id != profile.id:
            return jsonify({'error': f'Access denied for application {app.id}'}), 403
    
    # Update all
    for app in applications:
        app.status = new_status
    
    db.session.commit()
    
    return jsonify({
        'message': f'{len(applications)} applications updated to {new_status}',
        'count': len(applications)
    })
