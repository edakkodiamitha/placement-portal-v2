"""
Scheduled Background Jobs
=========================
Daily reminders and monthly reports
"""

from celery_config import celery
from datetime import datetime, timedelta
import os
import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def get_app_context():
    """Get Flask application context for database access"""
    from app import create_app
    app = create_app()
    return app.app_context()


@celery.task(name='jobs.scheduled.send_deadline_reminders')
def send_deadline_reminders():
    """
    Daily Job: Send reminders to students about upcoming deadlines
    
    - Checks drives with deadlines in next 24-48 hours
    - Sends reminders via email/webhook
    """
    with get_app_context():
        from models import PlacementDrive, StudentProfile, Application
        from extensions import db
        
        tomorrow = datetime.utcnow() + timedelta(days=1)
        day_after = datetime.utcnow() + timedelta(days=2)
        
        # Get drives with upcoming deadlines
        upcoming_drives = PlacementDrive.query.filter(
            PlacementDrive.status == 'approved',
            PlacementDrive.application_deadline >= tomorrow,
            PlacementDrive.application_deadline <= day_after
        ).all()
        
        if not upcoming_drives:
            return {'message': 'No upcoming deadlines', 'count': 0}
        
        # Get all students
        students = StudentProfile.query.all()
        
        notifications_sent = 0
        
        for student in students:
            # Get eligible drives student hasn't applied to
            applied_drive_ids = [a.drive_id for a in student.applications.all()]
            
            eligible_drives = [
                d for d in upcoming_drives 
                if d.id not in applied_drive_ids and (student.cgpa or 0) >= d.min_cgpa
            ]
            
            if eligible_drives:
                # Send notification
                message = create_deadline_reminder(student, eligible_drives)
                
                # Try webhook first (Google Chat)
                webhook_url = os.environ.get('GOOGLE_CHAT_WEBHOOK')
                if webhook_url:
                    send_webhook_notification(webhook_url, message)
                    notifications_sent += 1
                
                # Try email
                if student.user.email:
                    send_email_notification(student.user.email, 'Upcoming Placement Deadlines', message)
                    notifications_sent += 1
        
        return {
            'message': f'Sent {notifications_sent} deadline reminders',
            'drives_count': len(upcoming_drives),
            'notifications': notifications_sent
        }


@celery.task(name='jobs.scheduled.generate_monthly_report')
def generate_monthly_report():
    """
    Monthly Job: Generate placement activity report for admin
    
    - Runs on 1st of each month
    - Generates HTML report
    - Sends to admin via email
    """
    with get_app_context():
        from models import PlacementDrive, Application, User, StudentProfile, CompanyProfile
        from extensions import db
        
        # Get last month's date range
        today = datetime.utcnow()
        first_of_month = today.replace(day=1)
        last_month_end = first_of_month - timedelta(days=1)
        last_month_start = last_month_end.replace(day=1)
        
        # Gather statistics
        drives_conducted = PlacementDrive.query.filter(
            PlacementDrive.created_at >= last_month_start,
            PlacementDrive.created_at <= last_month_end
        ).count()
        
        applications_received = Application.query.filter(
            Application.application_date >= last_month_start,
            Application.application_date <= last_month_end
        ).count()
        
        students_selected = Application.query.filter(
            Application.application_date >= last_month_start,
            Application.application_date <= last_month_end,
            Application.status == 'selected'
        ).count()
        
        new_companies = User.query.filter(
            User.role == 'company',
            User.created_at >= last_month_start,
            User.created_at <= last_month_end
        ).count()
        
        new_students = User.query.filter(
            User.role == 'student',
            User.created_at >= last_month_start,
            User.created_at <= last_month_end
        ).count()
        
        # Top companies by applications
        top_companies = db.session.query(
            CompanyProfile.company_name,
            db.func.count(Application.id).label('app_count')
        ).join(
            PlacementDrive, CompanyProfile.id == PlacementDrive.company_id
        ).join(
            Application, PlacementDrive.id == Application.drive_id
        ).filter(
            Application.application_date >= last_month_start,
            Application.application_date <= last_month_end
        ).group_by(CompanyProfile.id).order_by(db.desc('app_count')).limit(5).all()
        
        # Generate HTML report
        report_html = generate_report_html({
            'month': last_month_start.strftime('%B %Y'),
            'drives_conducted': drives_conducted,
            'applications_received': applications_received,
            'students_selected': students_selected,
            'new_companies': new_companies,
            'new_students': new_students,
            'top_companies': top_companies
        })
        
        # Send to admin
        admin = User.query.filter_by(role='admin').first()
        if admin:
            send_email_notification(
                admin.email,
                f'Monthly Placement Report - {last_month_start.strftime("%B %Y")}',
                report_html,
                is_html=True
            )
        
        return {
            'message': 'Monthly report generated',
            'month': last_month_start.strftime('%B %Y'),
            'stats': {
                'drives': drives_conducted,
                'applications': applications_received,
                'selections': students_selected
            }
        }


def create_deadline_reminder(student, drives):
    """Create reminder message for student"""
    message = f"Hi {student.name}!\n\n"
    message += "⏰ Upcoming Placement Deadlines:\n\n"
    
    for drive in drives:
        deadline = drive.application_deadline.strftime('%d %b %Y, %I:%M %p')
        message += f"📌 {drive.job_title} at {drive.company.company_name}\n"
        message += f"   Package: {drive.package}\n"
        message += f"   Deadline: {deadline}\n\n"
    
    message += "Don't miss out! Apply now on the Placement Portal."
    return message


def generate_report_html(data):
    """Generate HTML report"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            h1 {{ color: #2c3e50; }}
            .stat-box {{ background: #f8f9fa; padding: 15px; margin: 10px 0; border-radius: 8px; }}
            .stat-value {{ font-size: 24px; font-weight: bold; color: #3498db; }}
            table {{ border-collapse: collapse; width: 100%; margin-top: 20px; }}
            th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
            th {{ background: #3498db; color: white; }}
        </style>
    </head>
    <body>
        <h1>📊 Monthly Placement Report - {data['month']}</h1>
        
        <div class="stat-box">
            <p>Placement Drives Conducted: <span class="stat-value">{data['drives_conducted']}</span></p>
        </div>
        
        <div class="stat-box">
            <p>Applications Received: <span class="stat-value">{data['applications_received']}</span></p>
        </div>
        
        <div class="stat-box">
            <p>Students Selected: <span class="stat-value">{data['students_selected']}</span></p>
        </div>
        
        <div class="stat-box">
            <p>New Company Registrations: <span class="stat-value">{data['new_companies']}</span></p>
        </div>
        
        <div class="stat-box">
            <p>New Student Registrations: <span class="stat-value">{data['new_students']}</span></p>
        </div>
        
        <h2>Top Companies by Applications</h2>
        <table>
            <tr><th>Company</th><th>Applications</th></tr>
            {''.join(f"<tr><td>{c[0]}</td><td>{c[1]}</td></tr>" for c in data['top_companies'])}
        </table>
        
        <p style="margin-top: 30px; color: #7f8c8d;">
            Generated automatically by Placement Portal System
        </p>
    </body>
    </html>
    """


def send_webhook_notification(webhook_url, message):
    """Send notification to Google Chat webhook"""
    try:
        payload = {'text': message}
        requests.post(webhook_url, json=payload, timeout=10)
    except Exception as e:
        print(f"Webhook notification failed: {e}")


def send_email_notification(to_email, subject, body, is_html=False):
    """Send email notification"""
    smtp_host = os.environ.get('SMTP_HOST', 'localhost')
    smtp_port = int(os.environ.get('SMTP_PORT', 587))
    smtp_user = os.environ.get('SMTP_USER')
    smtp_pass = os.environ.get('SMTP_PASS')
    from_email = os.environ.get('FROM_EMAIL', 'noreply@placement.edu')
    
    if not smtp_user or not smtp_pass:
        print(f"Email notification skipped (SMTP not configured): {subject}")
        return
    
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = from_email
        msg['To'] = to_email
        
        if is_html:
            msg.attach(MIMEText(body, 'html'))
        else:
            msg.attach(MIMEText(body, 'plain'))
        
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.sendmail(from_email, to_email, msg.as_string())
        
        print(f"Email sent to {to_email}: {subject}")
    except Exception as e:
        print(f"Email notification failed: {e}")
