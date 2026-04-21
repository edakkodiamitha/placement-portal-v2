"""
Export Jobs
===========
Async export functionality for CSV downloads
"""

from celery_config import celery
from datetime import datetime
import csv
import os
import io


def get_app_context():
    """Get Flask application context"""
    from app import create_app
    app = create_app()
    return app.app_context()


@celery.task(name='jobs.exports.export_student_applications')
def export_student_applications(student_id, user_email):
    """
    User Triggered Job: Export student's application history as CSV
    
    - Generates CSV with all applications
    - Saves to exports folder
    - Sends notification when complete
    """
    with get_app_context():
        from models import StudentProfile, Application
        from jobs.scheduled import send_email_notification
        
        student = StudentProfile.query.get(student_id)
        if not student:
            return {'error': 'Student not found'}
        
        applications = Application.query.filter_by(student_id=student_id).all()
        
        # Create CSV
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow([
            'Application ID',
            'Company Name',
            'Job Title',
            'Package',
            'Location',
            'Application Date',
            'Status',
            'Remarks'
        ])
        
        # Data rows
        for app in applications:
            drive = app.placement_drive
            company = drive.company if drive else None
            
            writer.writerow([
                app.id,
                company.company_name if company else 'N/A',
                drive.job_title if drive else 'N/A',
                drive.package if drive else 'N/A',
                drive.location if drive else 'N/A',
                app.application_date.strftime('%Y-%m-%d %H:%M') if app.application_date else 'N/A',
                app.status,
                app.remarks or ''
            ])
        
        csv_content = output.getvalue()
        output.close()
        
        # Save file
        exports_folder = os.path.join(os.path.dirname(__file__), '..', '..', 'exports')
        os.makedirs(exports_folder, exist_ok=True)
        
        filename = f"applications_{student.roll_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = os.path.join(exports_folder, filename)
        
        with open(filepath, 'w', newline='') as f:
            f.write(csv_content)
        
        # Send notification
        if user_email:
            send_email_notification(
                user_email,
                'Your Application Export is Ready',
                f"Hi {student.name},\n\nYour application history export is ready.\n\n"
                f"File: {filename}\n"
                f"Total Applications: {len(applications)}\n\n"
                "You can download this file from your dashboard.\n\n"
                "Best regards,\nPlacement Portal"
            )
        
        return {
            'message': 'Export complete',
            'filename': filename,
            'filepath': filepath,
            'count': len(applications)
        }


@celery.task(name='jobs.exports.export_drive_applications')
def export_drive_applications(drive_id, company_id):
    """
    Export all applications for a placement drive (for companies)
    """
    with get_app_context():
        from models import PlacementDrive, Application, CompanyProfile
        
        drive = PlacementDrive.query.get(drive_id)
        if not drive or drive.company_id != company_id:
            return {'error': 'Drive not found or access denied'}
        
        applications = Application.query.filter_by(drive_id=drive_id).all()
        
        # Create CSV
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow([
            'Application ID',
            'Student Name',
            'Roll Number',
            'Email',
            'Phone',
            'Branch',
            'CGPA',
            'Graduation Year',
            'Application Date',
            'Status',
            'Remarks'
        ])
        
        # Data rows
        for app in applications:
            student = app.student
            user = student.user if student else None
            
            writer.writerow([
                app.id,
                student.name if student else 'N/A',
                student.roll_number if student else 'N/A',
                user.email if user else 'N/A',
                student.phone if student else 'N/A',
                student.branch if student else 'N/A',
                student.cgpa if student else 'N/A',
                student.graduation_year if student else 'N/A',
                app.application_date.strftime('%Y-%m-%d %H:%M') if app.application_date else 'N/A',
                app.status,
                app.remarks or ''
            ])
        
        csv_content = output.getvalue()
        output.close()
        
        # Save file
        exports_folder = os.path.join(os.path.dirname(__file__), '..', '..', 'exports')
        os.makedirs(exports_folder, exist_ok=True)
        
        filename = f"drive_{drive_id}_applications_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = os.path.join(exports_folder, filename)
        
        with open(filepath, 'w', newline='') as f:
            f.write(csv_content)
        
        return {
            'message': 'Export complete',
            'filename': filename,
            'filepath': filepath,
            'count': len(applications)
        }


@celery.task(name='jobs.exports.export_admin_report')
def export_admin_report(report_type='all'):
    """
    Export comprehensive admin report
    """
    with get_app_context():
        from models import User, PlacementDrive, Application, StudentProfile, CompanyProfile
        from extensions import db
        
        exports_folder = os.path.join(os.path.dirname(__file__), '..', '..', 'exports')
        os.makedirs(exports_folder, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        files_created = []
        
        if report_type in ['all', 'students']:
            # Export students
            output = io.StringIO()
            writer = csv.writer(output)
            writer.writerow(['ID', 'Name', 'Email', 'Roll Number', 'Branch', 'CGPA', 'Graduation Year', 'Applications Count', 'Selected Count', 'Created At'])
            
            students = StudentProfile.query.all()
            for s in students:
                selected_count = s.applications.filter_by(status='selected').count()
                writer.writerow([
                    s.id, s.name, s.user.email, s.roll_number, s.branch, s.cgpa,
                    s.graduation_year, s.applications.count(), selected_count,
                    s.user.created_at.strftime('%Y-%m-%d') if s.user.created_at else 'N/A'
                ])
            
            filename = f"students_report_{timestamp}.csv"
            with open(os.path.join(exports_folder, filename), 'w', newline='') as f:
                f.write(output.getvalue())
            files_created.append(filename)
            output.close()
        
        if report_type in ['all', 'companies']:
            # Export companies
            output = io.StringIO()
            writer = csv.writer(output)
            writer.writerow(['ID', 'Company Name', 'Email', 'HR Contact', 'Website', 'Drives Count', 'Status', 'Created At'])
            
            companies = CompanyProfile.query.all()
            for c in companies:
                writer.writerow([
                    c.id, c.company_name, c.user.email, c.hr_name, c.website,
                    c.placement_drives.count(),
                    'Approved' if c.user.is_approved else 'Pending',
                    c.user.created_at.strftime('%Y-%m-%d') if c.user.created_at else 'N/A'
                ])
            
            filename = f"companies_report_{timestamp}.csv"
            with open(os.path.join(exports_folder, filename), 'w', newline='') as f:
                f.write(output.getvalue())
            files_created.append(filename)
            output.close()
        
        if report_type in ['all', 'drives']:
            # Export drives
            output = io.StringIO()
            writer = csv.writer(output)
            writer.writerow(['ID', 'Company', 'Job Title', 'Package', 'Location', 'Min CGPA', 'Deadline', 'Status', 'Applications', 'Selected'])
            
            drives = PlacementDrive.query.all()
            for d in drives:
                selected = d.applications.filter_by(status='selected').count()
                writer.writerow([
                    d.id, d.company.company_name if d.company else 'N/A',
                    d.job_title, d.package, d.location, d.min_cgpa,
                    d.application_deadline.strftime('%Y-%m-%d') if d.application_deadline else 'N/A',
                    d.status, d.applications.count(), selected
                ])
            
            filename = f"drives_report_{timestamp}.csv"
            with open(os.path.join(exports_folder, filename), 'w', newline='') as f:
                f.write(output.getvalue())
            files_created.append(filename)
            output.close()
        
        return {
            'message': 'Admin report exported',
            'files': files_created,
            'folder': exports_folder
        }
