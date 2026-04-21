"""
Authentication API
==================
Login, register, and token management
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token, create_refresh_token, 
    jwt_required, get_jwt_identity, get_jwt
)
from datetime import datetime
from extensions import db, cache
from models import User, CompanyProfile, StudentProfile

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Login endpoint for all user types
    
    Request Body:
        email: str
        password: str
    
    Returns:
        access_token, refresh_token, user data
    """
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password required'}), 400
    
    user = User.query.filter_by(email=data['email']).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid email or password'}), 401
    
    if not user.is_active:
        return jsonify({'error': 'Account is deactivated'}), 403
    
    if user.is_blacklisted:
        return jsonify({'error': 'Account is blacklisted'}), 403
    
    if user.role == 'company' and not user.is_approved:
        return jsonify({'error': 'Account pending admin approval'}), 403
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.session.commit()
    
    # Create tokens
    identity = {'id': user.id, 'role': user.role}
    access_token = create_access_token(identity=identity)
    refresh_token = create_refresh_token(identity=identity)
    
    return jsonify({
        'message': 'Login successful',
        'access_token': access_token,
        'refresh_token': refresh_token,
        'user': user.to_dict()
    })


@auth_bp.route('/register/student', methods=['POST'])
def register_student():
    """
    Register a new student
    
    Request Body:
        email, username, password, name, roll_number, phone,
        branch, cgpa, graduation_year
    """
    data = request.get_json()
    
    required = ['email', 'username', 'password', 'name', 'roll_number']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    # Check existing
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 409
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already taken'}), 409
    
    if StudentProfile.query.filter_by(roll_number=data['roll_number']).first():
        return jsonify({'error': 'Roll number already registered'}), 409
    
    # Create user
    user = User(
        email=data['email'],
        username=data['username'],
        role='student',
        is_active=True,
        is_approved=True  # Students don't need approval
    )
    user.set_password(data['password'])
    db.session.add(user)
    db.session.flush()
    
    # Create profile
    profile = StudentProfile(
        user_id=user.id,
        name=data['name'],
        roll_number=data['roll_number'],
        phone=data.get('phone'),
        branch=data.get('branch'),
        cgpa=data.get('cgpa'),
        graduation_year=data.get('graduation_year')
    )
    db.session.add(profile)
    db.session.commit()
    
    return jsonify({
        'message': 'Registration successful',
        'user': user.to_dict()
    }), 201


@auth_bp.route('/register/company', methods=['POST'])
def register_company():
    """
    Register a new company (requires admin approval)
    
    Request Body:
        email, username, password, company_name, hr_name, hr_email,
        hr_phone, website, description, industry
    """
    data = request.get_json()
    
    required = ['email', 'username', 'password', 'company_name']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400
    
    # Check existing
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 409
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already taken'}), 409
    
    # Create user
    user = User(
        email=data['email'],
        username=data['username'],
        role='company',
        is_active=True,
        is_approved=False  # Needs admin approval
    )
    user.set_password(data['password'])
    db.session.add(user)
    db.session.flush()
    
    # Create profile
    profile = CompanyProfile(
        user_id=user.id,
        company_name=data['company_name'],
        hr_name=data.get('hr_name'),
        hr_email=data.get('hr_email'),
        hr_phone=data.get('hr_phone'),
        website=data.get('website'),
        description=data.get('description'),
        industry=data.get('industry')
    )
    db.session.add(profile)
    db.session.commit()
    
    return jsonify({
        'message': 'Registration successful. Awaiting admin approval.',
        'user': user.to_dict()
    }), 201


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token"""
    identity = get_jwt_identity()
    access_token = create_access_token(identity=identity)
    return jsonify({'access_token': access_token})


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Get current user profile"""
    identity = get_jwt_identity()
    user = User.query.get(identity['id'])
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify({'user': user.to_dict()})


@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """Change user password"""
    identity = get_jwt_identity()
    data = request.get_json()
    
    if not data.get('current_password') or not data.get('new_password'):
        return jsonify({'error': 'Current and new password required'}), 400
    
    user = User.query.get(identity['id'])
    
    if not user.check_password(data['current_password']):
        return jsonify({'error': 'Current password is incorrect'}), 401
    
    user.set_password(data['new_password'])
    db.session.commit()
    
    return jsonify({'message': 'Password changed successfully'})
