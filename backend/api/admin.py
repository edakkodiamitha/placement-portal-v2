"""
Admin API
=========
Dashboard, user management, approvals
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from functools import wraps
from extensions import db, cache
from models import User, CompanyProfile, StudentProfile, PlacementDrive, Application

admin_bp = Blueprint('admin', __name__)


def admin_required(fn):
    """Decorator to require admin role"""
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        identity = get_jwt_identity()
        if identity['role'] != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return fn(*args, **kwargs)
    return wrapper


@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def dashboard():
    """Get admin dashboard statistics"""
    stats = {
        'total_students': User.query.filter_by(role='student').count(),
        'total_companies': User.query.filter_by(role='company').count(),
        'pending_companies': User.query.filter_by(role='company', is_approved=False).count(),
        'total_drives': PlacementDrive.query.count(),
        'pending_drives': PlacementDrive.query.filter_by(status='pending').count(),
        'approved_drives': PlacementDrive.query.filter_by(status='approved').count(),
        'total_applications': Application.query.count(),
        'selected_students': Application.query.filter_by(status='selected').count()
    }
    
    # Recent activities
    recent_companies = User.query.filter_by(role='company').order_by(User.created_at.desc()).limit(5).all()
    recent_students = User.query.filter_by(role='student').order_by(User.created_at.desc()).limit(5).all()
    recent_drives = PlacementDrive.query.order_by(PlacementDrive.created_at.desc()).limit(5).all()
    
    return jsonify({
        'stats': stats,
        'recent_companies': [u.to_dict() for u in recent_companies],
        'recent_students': [u.to_dict() for u in recent_students],
        'recent_drives': [d.to_dict(include_company=True) for d in recent_drives]
    })


# ============ Company Management ============

@admin_bp.route('/companies', methods=['GET'])
@admin_required
def list_companies():
    """List all companies with filters"""
    status = request.args.get('status')  # pending, approved, rejected
    search = request.args.get('search')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = User.query.filter_by(role='company')
    
    if status == 'pending':
        query = query.filter_by(is_approved=False)
    elif status == 'approved':
        query = query.filter_by(is_approved=True)
    
    if search:
        query = query.join(CompanyProfile).filter(
            CompanyProfile.company_name.ilike(f'%{search}%')
        )
    
    pagination = query.order_by(User.created_at.desc()).paginate(page=page, per_page=per_page)
    
    return jsonify({
        'companies': [u.to_dict() for u in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page
    })


@admin_bp.route('/companies/<int:user_id>/approve', methods=['POST'])
@admin_required
def approve_company(user_id):
    """Approve a company registration"""
    user = User.query.get_or_404(user_id)
    
    if user.role != 'company':
        return jsonify({'error': 'Not a company account'}), 400
    
    user.is_approved = True
    db.session.commit()
    
    # Clear cache
    cache.delete('pending_companies')
    
    return jsonify({'message': 'Company approved', 'user': user.to_dict()})


@admin_bp.route('/companies/<int:user_id>/reject', methods=['POST'])
@admin_required
def reject_company(user_id):
    """Reject a company registration"""
    user = User.query.get_or_404(user_id)
    data = request.get_json() or {}
    
    if user.role != 'company':
        return jsonify({'error': 'Not a company account'}), 400
    
    user.is_active = False
    db.session.commit()
    
    return jsonify({'message': 'Company rejected', 'reason': data.get('reason')})


@admin_bp.route('/companies/<int:user_id>/blacklist', methods=['POST'])
@admin_required
def blacklist_company(user_id):
    """Blacklist a company"""
    user = User.query.get_or_404(user_id)
    data = request.get_json() or {}
    
    if user.role != 'company':
        return jsonify({'error': 'Not a company account'}), 400
    
    user.is_blacklisted = not user.is_blacklisted
    db.session.commit()
    
    status = 'blacklisted' if user.is_blacklisted else 'unblacklisted'
    return jsonify({'message': f'Company {status}', 'user': user.to_dict()})


# ============ Student Management ============

@admin_bp.route('/students', methods=['GET'])
@admin_required
def list_students():
    """List all students with filters"""
    search = request.args.get('search')
    branch = request.args.get('branch')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = User.query.filter_by(role='student')
    
    if search:
        query = query.join(StudentProfile).filter(
            db.or_(
                StudentProfile.name.ilike(f'%{search}%'),
                StudentProfile.roll_number.ilike(f'%{search}%')
            )
        )
    
    if branch:
        query = query.join(StudentProfile).filter(StudentProfile.branch == branch)
    
    pagination = query.order_by(User.created_at.desc()).paginate(page=page, per_page=per_page)
    
    return jsonify({
        'students': [u.to_dict() for u in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page
    })


@admin_bp.route('/students/<int:user_id>', methods=['GET'])
@admin_required
def get_student(user_id):
    """Get student details with applications"""
    user = User.query.get_or_404(user_id)
    
    if user.role != 'student':
        return jsonify({'error': 'Not a student account'}), 400
    
    applications = Application.query.filter_by(student_id=user.student_profile.id).all()
    
    return jsonify({
        'student': user.to_dict(),
        'applications': [a.to_dict(include_details=True) for a in applications]
    })


@admin_bp.route('/students/<int:user_id>/blacklist', methods=['POST'])
@admin_required
def blacklist_student(user_id):
    """Blacklist a student"""
    user = User.query.get_or_404(user_id)
    
    if user.role != 'student':
        return jsonify({'error': 'Not a student account'}), 400
    
    user.is_blacklisted = not user.is_blacklisted
    db.session.commit()
    
    status = 'blacklisted' if user.is_blacklisted else 'unblacklisted'
    return jsonify({'message': f'Student {status}', 'user': user.to_dict()})


# ============ Drive Management ============

@admin_bp.route('/drives', methods=['GET'])
@admin_required
def list_drives():
    """List all placement drives"""
    status = request.args.get('status')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = PlacementDrive.query
    
    if status:
        query = query.filter_by(status=status)
    
    pagination = query.order_by(PlacementDrive.created_at.desc()).paginate(page=page, per_page=per_page)
    
    return jsonify({
        'drives': [d.to_dict(include_company=True) for d in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page
    })


@admin_bp.route('/drives/<int:drive_id>/approve', methods=['POST'])
@admin_required
def approve_drive(drive_id):
    """Approve a placement drive"""
    drive = PlacementDrive.query.get_or_404(drive_id)
    drive.status = 'approved'
    db.session.commit()
    
    cache.delete('approved_drives')
    
    return jsonify({'message': 'Drive approved', 'drive': drive.to_dict()})


@admin_bp.route('/drives/<int:drive_id>/reject', methods=['POST'])
@admin_required
def reject_drive(drive_id):
    """Reject a placement drive"""
    drive = PlacementDrive.query.get_or_404(drive_id)
    data = request.get_json() or {}
    
    drive.status = 'rejected'
    db.session.commit()
    
    return jsonify({'message': 'Drive rejected', 'reason': data.get('reason')})


# ============ Applications ============

@admin_bp.route('/applications', methods=['GET'])
@admin_required
def list_applications():
    """List all applications"""
    status = request.args.get('status')
    drive_id = request.args.get('drive_id', type=int)
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    query = Application.query
    
    if status:
        query = query.filter_by(status=status)
    if drive_id:
        query = query.filter_by(drive_id=drive_id)
    
    pagination = query.order_by(Application.application_date.desc()).paginate(page=page, per_page=per_page)
    
    return jsonify({
        'applications': [a.to_dict(include_details=True) for a in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page
    })


# ============ Search ============

@admin_bp.route('/search', methods=['GET'])
@admin_required
def search():
    """Global search across students and companies"""
    query = request.args.get('q', '')
    
    if len(query) < 2:
        return jsonify({'error': 'Query too short'}), 400
    
    students = User.query.filter_by(role='student').join(StudentProfile).filter(
        db.or_(
            StudentProfile.name.ilike(f'%{query}%'),
            StudentProfile.roll_number.ilike(f'%{query}%'),
            User.email.ilike(f'%{query}%')
        )
    ).limit(10).all()
    
    companies = User.query.filter_by(role='company').join(CompanyProfile).filter(
        db.or_(
            CompanyProfile.company_name.ilike(f'%{query}%'),
            User.email.ilike(f'%{query}%')
        )
    ).limit(10).all()
    
    return jsonify({
        'students': [u.to_dict() for u in students],
        'companies': [u.to_dict() for u in companies]
    })
