"""
Models for Placement Portal V2
==============================
Unified user model with role-based access control
"""

from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime


class User(db.Model):
    """Unified user model for Admin, Company, and Student"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin, company, student
    
    is_active = db.Column(db.Boolean, default=True)
    is_approved = db.Column(db.Boolean, default=False)
    is_blacklisted = db.Column(db.Boolean, default=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    company_profile = db.relationship('CompanyProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    student_profile = db.relationship('StudentProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        data = {
            'id': self.id,
            'email': self.email,
            'username': self.username,
            'role': self.role,
            'is_active': self.is_active,
            'is_approved': self.is_approved,
            'is_blacklisted': self.is_blacklisted,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }
        
        if self.role == 'company' and self.company_profile:
            data['profile'] = self.company_profile.to_dict()
        elif self.role == 'student' and self.student_profile:
            data['profile'] = self.student_profile.to_dict()
        
        return data


class CompanyProfile(db.Model):
    """Company profile details"""
    __tablename__ = 'company_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    
    company_name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    industry = db.Column(db.String(100))
    website = db.Column(db.String(255))
    logo_url = db.Column(db.String(255))
    
    hr_name = db.Column(db.String(100))
    hr_email = db.Column(db.String(120))
    hr_phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    city = db.Column(db.String(100))
    
    employee_count = db.Column(db.String(50))
    founded_year = db.Column(db.Integer)
    
    # Relationships
    placement_drives = db.relationship('PlacementDrive', backref='company', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'company_name': self.company_name,
            'description': self.description,
            'industry': self.industry,
            'website': self.website,
            'logo_url': self.logo_url,
            'hr_name': self.hr_name,
            'hr_email': self.hr_email,
            'hr_phone': self.hr_phone,
            'address': self.address,
            'city': self.city,
            'employee_count': self.employee_count,
            'founded_year': self.founded_year,
            'drives_count': self.placement_drives.count()
        }


class StudentProfile(db.Model):
    """Student profile details"""
    __tablename__ = 'student_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    
    name = db.Column(db.String(100), nullable=False)
    roll_number = db.Column(db.String(50), unique=True)
    phone = db.Column(db.String(20))
    
    branch = db.Column(db.String(100))
    cgpa = db.Column(db.Float)
    graduation_year = db.Column(db.Integer)
    
    resume_path = db.Column(db.String(255))
    skills = db.Column(db.Text)  # JSON array of skills
    
    # Relationships
    applications = db.relationship('Application', backref='student', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'roll_number': self.roll_number,
            'phone': self.phone,
            'branch': self.branch,
            'cgpa': self.cgpa,
            'graduation_year': self.graduation_year,
            'resume_path': self.resume_path,
            'skills': self.skills,
            'applications_count': self.applications.count()
        }


class PlacementDrive(db.Model):
    """Placement drive / job posting"""
    __tablename__ = 'placement_drives'
    
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company_profiles.id'), nullable=False)
    
    job_title = db.Column(db.String(200), nullable=False)
    job_description = db.Column(db.Text, nullable=False)
    eligibility_criteria = db.Column(db.Text)
    
    eligible_branches = db.Column(db.String(500))  # Comma-separated branches
    min_cgpa = db.Column(db.Float, default=0.0)
    graduation_year = db.Column(db.Integer)
    
    package = db.Column(db.String(100))
    location = db.Column(db.String(200))
    job_type = db.Column(db.String(50))  # Full-time, Internship, etc.
    
    application_deadline = db.Column(db.DateTime, nullable=False)
    drive_date = db.Column(db.DateTime)
    
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected, closed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    applications = db.relationship('Application', backref='placement_drive', lazy='dynamic')
    
    @property
    def is_open(self):
        return self.status == 'approved' and self.application_deadline > datetime.utcnow()
    
    def to_dict(self, include_company=False):
        data = {
            'id': self.id,
            'company_id': self.company_id,
            'job_title': self.job_title,
            'job_description': self.job_description,
            'eligibility_criteria': self.eligibility_criteria,
            'eligible_branches': self.eligible_branches,
            'min_cgpa': self.min_cgpa,
            'graduation_year': self.graduation_year,
            'package': self.package,
            'location': self.location,
            'job_type': self.job_type,
            'application_deadline': self.application_deadline.isoformat() if self.application_deadline else None,
            'drive_date': self.drive_date.isoformat() if self.drive_date else None,
            'status': self.status,
            'is_open': self.is_open,
            'applications_count': self.applications.count(),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
        
        if include_company and self.company:
            data['company'] = {
                'id': self.company.id,
                'name': self.company.company_name,
                'logo_url': self.company.logo_url
            }
        
        return data


class Application(db.Model):
    """Student application to a placement drive"""
    __tablename__ = 'applications'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profiles.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('placement_drives.id'), nullable=False)
    
    application_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='applied')  # applied, shortlisted, selected, rejected
    
    remarks = db.Column(db.Text)
    interview_date = db.Column(db.DateTime)
    
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Unique constraint
    __table_args__ = (
        db.UniqueConstraint('student_id', 'drive_id', name='unique_application'),
    )
    
    def to_dict(self, include_details=False):
        data = {
            'id': self.id,
            'student_id': self.student_id,
            'drive_id': self.drive_id,
            'application_date': self.application_date.isoformat() if self.application_date else None,
            'status': self.status,
            'remarks': self.remarks,
            'interview_date': self.interview_date.isoformat() if self.interview_date else None
        }
        
        if include_details:
            if self.student:
                data['student'] = self.student.to_dict()
            if self.placement_drive:
                data['drive'] = self.placement_drive.to_dict(include_company=True)
        
        return data
