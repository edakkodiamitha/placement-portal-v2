"""
Public Drives API
=================
Public endpoints for viewing approved drives
"""

from flask import Blueprint, request, jsonify
from datetime import datetime
from extensions import db, cache
from models import PlacementDrive, CompanyProfile

drives_bp = Blueprint('drives', __name__)


@drives_bp.route('/', methods=['GET'])
@cache.cached(timeout=60, query_string=True)
def list_public_drives():
    """
    List approved placement drives (public)
    No authentication required
    """
    search = request.args.get('search')
    company_id = request.args.get('company_id', type=int)
    location = request.args.get('location')
    job_type = request.args.get('job_type')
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
                PlacementDrive.location.ilike(f'%{search}%')
            )
        )
    
    if company_id:
        query = query.filter_by(company_id=company_id)
    
    if location:
        query = query.filter(PlacementDrive.location.ilike(f'%{location}%'))
    
    if job_type:
        query = query.filter_by(job_type=job_type)
    
    pagination = query.order_by(PlacementDrive.application_deadline.asc()).paginate(page=page, per_page=per_page)
    
    return jsonify({
        'drives': [d.to_dict(include_company=True) for d in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': pagination.page
    })


@drives_bp.route('/<int:drive_id>', methods=['GET'])
@cache.cached(timeout=60)
def get_drive(drive_id):
    """Get drive details (public)"""
    drive = PlacementDrive.query.filter_by(id=drive_id, status='approved').first_or_404()
    return jsonify({'drive': drive.to_dict(include_company=True)})


@drives_bp.route('/companies', methods=['GET'])
@cache.cached(timeout=300)
def list_companies():
    """List approved companies with active drives"""
    companies = CompanyProfile.query.join(
        PlacementDrive, CompanyProfile.id == PlacementDrive.company_id
    ).filter(
        PlacementDrive.status == 'approved',
        PlacementDrive.application_deadline > datetime.utcnow()
    ).distinct().all()
    
    return jsonify({
        'companies': [c.to_dict() for c in companies]
    })


@drives_bp.route('/stats', methods=['GET'])
@cache.cached(timeout=300)
def get_stats():
    """Get public placement statistics"""
    total_drives = PlacementDrive.query.filter_by(status='approved').count()
    active_drives = PlacementDrive.query.filter(
        PlacementDrive.status == 'approved',
        PlacementDrive.application_deadline > datetime.utcnow()
    ).count()
    total_companies = CompanyProfile.query.join(
        PlacementDrive, CompanyProfile.id == PlacementDrive.company_id
    ).distinct().count()
    
    return jsonify({
        'total_drives': total_drives,
        'active_drives': active_drives,
        'companies_hiring': total_companies
    })
