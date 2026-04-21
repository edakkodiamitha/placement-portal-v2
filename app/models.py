"""
models.py - Database Models for Placement Portal
=================================================
This file defines all database tables using SQLAlchemy ORM.
Each class represents a table in the SQLite database.

Models:
    - Admin: Institute placement cell administrators
    - Company: Companies that conduct placement drives
    - Student: Students who apply for placements
    - PlacementDrive: Job postings created by companies
    - Application: Student applications to placement drives
"""

from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime


# =============================================================================
# USER LOADER - Required by Flask-Login
# =============================================================================
@login_manager.user_loader
def load_user(user_id):
    """
    Flask-Login callback to reload user from session.
    
    User ID format: 'role_id' (e.g., 'admin_1', 'company_2', 'student_3')
    This format allows us to identify which table to query.
    
    Args:
        user_id: String in format 'role_id'
    
    Returns:
        User object (Admin, Company, or Student) or None
    """
    parts = user_id.split('_')
    if len(parts) != 2:
        return None
    role, id = parts[0], int(parts[1])
    
    # Query the appropriate table based on role
    if role == 'admin':
        return Admin.query.get(id)
    elif role == 'company':
        return Company.query.get(id)
    elif role == 'student':
        return Student.query.get(id)
    return None


# =============================================================================
# ADMIN MODEL - Institute Placement Cell
# =============================================================================
class Admin(UserMixin, db.Model):
    """
    Admin (Institute) Model
    -----------------------
    Represents placement cell administrators with full system access.
    Admin is pre-created in the database (no registration allowed).
    
    Permissions:
        - Approve/reject company registrations
        - Approve/reject placement drives
        - Manage all students and companies
        - View all applications and statistics
    """
    __tablename__ = 'admins'
    
    # Primary key - unique identifier
    id = db.Column(db.Integer, primary_key=True)
    
    # Login credentials
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)  # Hashed, never plain text
    
    # Profile information
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        """Hash and store password securely using Werkzeug."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password against stored hash."""
        return check_password_hash(self.password_hash, password)
    
    def get_id(self):
        """Return unique identifier for Flask-Login (format: role_id)."""
        return f'admin_{self.id}'
    
    @property
    def role(self):
        """Return user role for access control."""
        return 'admin'


# =============================================================================
# COMPANY MODEL - Recruiting Organizations
# =============================================================================
class Company(UserMixin, db.Model):
    """
    Company Model
    -------------
    Represents organizations that conduct placement drives.
    Companies must register and wait for admin approval before accessing the system.
    
    Workflow:
        1. Company registers → approval_status = 'pending'
        2. Admin approves → approval_status = 'approved'
        3. Company can now create placement drives
    
    Permissions (after approval):
        - Create placement drives
        - View applications for their drives
        - Shortlist/select/reject candidates
    """
    __tablename__ = 'companies'
    
    # Primary key
    id = db.Column(db.Integer, primary_key=True)
    
    # Login credentials
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    
    # Company profile information
    company_name = db.Column(db.String(200), nullable=False)
    hr_contact = db.Column(db.String(100))      # HR person's name
    hr_email = db.Column(db.String(120))        # HR contact email
    website = db.Column(db.String(200))         # Company website URL
    description = db.Column(db.Text)            # About the company
    
    # Status flags
    approval_status = db.Column(db.String(20), default='pending')  # pending/approved/rejected
    is_blacklisted = db.Column(db.Boolean, default=False)          # Blocked by admin
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship: One company can have many placement drives
    placement_drives = db.relationship('PlacementDrive', backref='company', lazy='dynamic')
    
    def set_password(self, password):
        """Hash and store password securely."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password against stored hash."""
        return check_password_hash(self.password_hash, password)
    
    def get_id(self):
        """Return unique identifier for Flask-Login."""
        return f'company_{self.id}'
    
    @property
    def role(self):
        """Return user role for access control."""
        return 'company'
    
    @property
    def is_approved(self):
        """Check if company can access the system."""
        return self.approval_status == 'approved' and not self.is_blacklisted


# =============================================================================
# STUDENT MODEL - Job Seekers
# =============================================================================
class Student(UserMixin, db.Model):
    """
    Student Model
    -------------
    Represents students who can apply for placement drives.
    Students can self-register and immediately access the system.
    
    Permissions:
        - View approved placement drives
        - Apply for drives (if eligible)
        - Track application status
        - Upload resume and manage profile
    """
    __tablename__ = 'students'
    
    # Primary key
    id = db.Column(db.Integer, primary_key=True)
    
    # Login credentials
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    
    # Personal information
    name = db.Column(db.String(100), nullable=False)
    roll_number = db.Column(db.String(50), unique=True)  # University roll number
    phone = db.Column(db.String(20))
    
    # Academic information
    branch = db.Column(db.String(100))           # e.g., Computer Science
    cgpa = db.Column(db.Float)                   # Cumulative GPA (0-10)
    graduation_year = db.Column(db.Integer)      # Expected graduation year
    
    # Documents
    resume_path = db.Column(db.String(255))      # Path to uploaded resume file
    
    # Status
    is_blacklisted = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship: One student can have many applications
    applications = db.relationship('Application', backref='student', lazy='dynamic')
    
    def set_password(self, password):
        """Hash and store password securely."""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password against stored hash."""
        return check_password_hash(self.password_hash, password)
    
    def get_id(self):
        """Return unique identifier for Flask-Login."""
        return f'student_{self.id}'
    
    @property
    def role(self):
        """Return user role for access control."""
        return 'student'


# =============================================================================
# PLACEMENT DRIVE MODEL - Job Postings
# =============================================================================
class PlacementDrive(db.Model):
    """
    Placement Drive Model
    ---------------------
    Represents a job posting/recruitment drive created by a company.
    Drives require admin approval before students can apply.
    
    Workflow:
        1. Company creates drive → status = 'pending'
        2. Admin approves → status = 'approved' (visible to students)
        3. Students apply before deadline
        4. Company reviews applications
        5. Drive closed → status = 'closed'
    """
    __tablename__ = 'placement_drives'
    
    # Primary key
    id = db.Column(db.Integer, primary_key=True)
    
    # Foreign key: Links to the company that created this drive
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    
    # Job details
    job_title = db.Column(db.String(200), nullable=False)        # e.g., Software Developer
    job_description = db.Column(db.Text, nullable=False)         # Full job description
    eligibility_criteria = db.Column(db.Text)                    # Requirements
    
    # Eligibility and compensation
    min_cgpa = db.Column(db.Float, default=0.0)                  # Minimum CGPA required
    package = db.Column(db.String(100))                          # e.g., "6-8 LPA"
    location = db.Column(db.String(200))                         # Job location
    
    # Timeline
    application_deadline = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Status: pending (awaiting approval), approved (open), rejected, closed
    status = db.Column(db.String(20), default='pending')
    
    # Relationship: One drive can have many applications
    applications = db.relationship('Application', backref='placement_drive', lazy='dynamic')
    
    @property
    def is_open(self):
        """Check if drive is currently accepting applications."""
        return self.status == 'approved' and self.application_deadline > datetime.utcnow()
    
    @property
    def application_count(self):
        """Return total number of applications for this drive."""
        return self.applications.count()


# =============================================================================
# APPLICATION MODEL - Student Applications
# =============================================================================
class Application(db.Model):
    """
    Application Model
    -----------------
    Represents a student's application to a placement drive.
    Links students to drives with status tracking.
    
    Status Flow:
        applied → shortlisted → selected (or rejected at any stage)
    
    Constraints:
        - One student can apply only once per drive (unique constraint)
    """
    __tablename__ = 'applications'
    
    # Primary key
    id = db.Column(db.Integer, primary_key=True)
    
    # Foreign keys: Links student to placement drive
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('placement_drives.id'), nullable=False)
    
    # Application details
    application_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Status: applied, shortlisted, selected, rejected
    status = db.Column(db.String(20), default='applied')
    
    # Optional remarks from company/admin
    remarks = db.Column(db.Text)
    
    # Unique constraint: Prevent duplicate applications
    # A student cannot apply twice to the same drive
    __table_args__ = (
        db.UniqueConstraint('student_id', 'drive_id', name='unique_application'),
    )
