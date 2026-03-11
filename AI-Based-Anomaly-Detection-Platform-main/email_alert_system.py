#!/usr/bin/env python3
"""
Email Alert System - Activity 4.4
Sends formatted email notifications for critical health anomalies

Based on reference image format with HTML styling
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from collections import defaultdict
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class EmailAlertSystem:
    """Email notification system with cooldown logic"""
    
    def __init__(self, cooldown_minutes=15):
        """
        Initialize email alert system
        
        Args:
            cooldown_minutes: Minimum minutes between alerts for same patient
        """
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.sender_email = os.getenv('SENDER_EMAIL', '')
        self.sender_password = os.getenv('SENDER_PASSWORD', '')
        self.recipient_emails = os.getenv('RECIPIENT_EMAILS', '').split(',')
        
        self.cooldown_minutes = cooldown_minutes
        self.last_alert_time = defaultdict(lambda: None)
        
    def can_send_alert(self, patient_id):
        """
        Check if enough time has passed since last alert for this patient
        
        Args:
            patient_id: Patient identifier
            
        Returns:
            bool: True if alert can be sent
        """
        last_time = self.last_alert_time[patient_id]
        
        if last_time is None:
            return True
            
        time_diff = datetime.now() - last_time
        return time_diff.total_seconds() >= (self.cooldown_minutes * 60)
    
    def create_email_html(self, anomaly_data):
        """
        Create HTML email body based on reference image format
        
        Args:
            anomaly_data: Dictionary with anomaly details
            
        Returns:
            str: HTML formatted email content
        """
        patient_id = anomaly_data['patient_id']
        score = anomaly_data['combined_score']
        vitals = anomaly_data['current_vitals']
        explainability = anomaly_data['explainability']
        timestamp = anomaly_data['timestamp']
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    background-color: #1a1a1a;
                    color: #ffffff;
                    margin: 0;
                    padding: 20px;
                }}
                .container {{
                    background-color: #2a2a2a;
                    border-radius: 10px;
                    padding: 30px;
                    max-width: 600px;
                    margin: 0 auto;
                    border-left: 5px solid #ff4444;
                }}
                .header {{
                    color: #ff4444;
                    font-size: 24px;
                    font-weight: bold;
                    margin-bottom: 20px;
                    text-align: center;
                }}
                .info-section {{
                    margin: 15px 0;
                }}
                .label {{
                    color: #ffffff;
                    font-weight: bold;
                    font-size: 14px;
                }}
                .value {{
                    color: #cccccc;
                    font-size: 14px;
                    margin-top: 5px;
                }}
                .vitals-table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin: 20px 0;
                    background-color: #1a1a1a;
                }}
                .vitals-table td {{
                    padding: 12px;
                    border: 1px solid #444444;
                }}
                .vitals-table td:first-child {{
                    font-weight: bold;
                    color: #ffffff;
                }}
                .vitals-table td:last-child {{
                    color: #cccccc;
                    text-align: right;
                }}
                .explainability {{
                    background-color: #1a1a1a;
                    padding: 15px;
                    border-radius: 5px;
                    margin: 20px 0;
                }}
                .explainability h3 {{
                    color: #ffffff;
                    margin-top: 0;
                    font-size: 16px;
                }}
                .explainability ul {{
                    margin: 10px 0;
                    padding-left: 20px;
                }}
                .explainability li {{
                    color: #cccccc;
                    margin: 8px 0;
                    font-size: 14px;
                }}
                .contributor {{
                    color: #ffffff;
                    font-weight: bold;
                    margin-top: 15px;
                    font-size: 14px;
                }}
                .footer {{
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 1px solid #444444;
                    color: #888888;
                    font-size: 12px;
                    text-align: center;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    Critical Health Anomaly Detected
                </div>
                
                <div class="info-section">
                    <div class="label">Patient ID: {patient_id}</div>
                </div>
                
                <div class="info-section">
                    <div class="label">Anomaly Score: <span style="color: #ff4444;">{score:.4f}</span></div>
                </div>
                
                <table class="vitals-table">
                    <tr>
                        <td>Heart Rate</td>
                        <td>{vitals['Heart Rate']}</td>
                    </tr>
                    <tr>
                        <td>SpO<sub>2</sub></td>
                        <td>{vitals['Oxygen Saturation']:.13f}</td>
                    </tr>
                    <tr>
                        <td>Temperature</td>
                        <td>{vitals['Body Temperature']:.13f}</td>
                    </tr>
                    <tr>
                        <td>Blood Pressure</td>
                        <td>{vitals['Systolic Blood Pressure']}/{vitals['Diastolic Blood Pressure']}</td>
                    </tr>
                </table>
                
                <div class="explainability">
                    <h3>Explainability</h3>
                    <ul>
        """
        
        # Add explainability bullet points
        for item in explainability['contributing_factors']:
            html += f"                        <li>{item}</li>\n"
        
        html += f"""
                    </ul>
                    <div class="contributor">
                        Primary Contributor: {explainability['primary_contributor']} ({explainability['primary_percentage']:.1f}%)
                    </div>
                </div>
                
                <div class="footer">
                    Alert generated at {timestamp}<br>
                    AI-Driven Healthcare Anomaly Detection System<br>
                    This is an automated alert. Please review patient immediately.
                </div>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def send_alert(self, anomaly_data):
        """
        Send email alert for critical anomaly
        
        Args:
            anomaly_data: Dictionary with anomaly details
            
        Returns:
            bool: True if email sent successfully
        """
        patient_id = anomaly_data['patient_id']
        
        # Check cooldown
        if not self.can_send_alert(patient_id):
            print(f"⏳ Alert cooldown active for {patient_id} - skipping email")
            return False
        
        # Check email configuration
        if not self.sender_email or not self.sender_password:
            print("⚠️  Email credentials not configured - skipping email alert")
            print(f"   Set SENDER_EMAIL and SENDER_PASSWORD in .env file")
            return False
        
        if not self.recipient_emails or not self.recipient_emails[0]:
            print("⚠️  No recipient emails configured - skipping email alert")
            print(f"   Set RECIPIENT_EMAILS in .env file")
            return False
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"🚨 Critical Health Anomaly Detected - Patient {patient_id}"
            msg['From'] = self.sender_email
            msg['To'] = ', '.join(self.recipient_emails)
            
            # Create HTML content
            html_content = self.create_email_html(anomaly_data)
            
            # Attach HTML part
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            # Update last alert time
            self.last_alert_time[patient_id] = datetime.now()
            
            print(f"📧 Email alert sent successfully for {patient_id}")
            print(f"   Recipients: {', '.join(self.recipient_emails)}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send email alert: {e}")
            return False
    
    def test_connection(self):
        """Test email server connection"""
        try:
            if not self.sender_email or not self.sender_password:
                print("❌ Email credentials not configured")
                print("   Add to .env file:")
                print("   SENDER_EMAIL=your-email@gmail.com")
                print("   SENDER_PASSWORD=your-app-password")
                print("   RECIPIENT_EMAILS=doctor@hospital.com,admin@hospital.com")
                return False
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
            
            print("✅ Email server connection successful")
            return True
            
        except Exception as e:
            print(f"❌ Email server connection failed: {e}")
            return False

def send_test_email():
    """Send a test email alert"""
    email_system = EmailAlertSystem(cooldown_minutes=15)
    
    # Test connection first
    if not email_system.test_connection():
        return
    
    # Create test anomaly data matching reference image
    test_data = {
        'patient_id': 'P002',
        'combined_score': 3.0113,
        'current_vitals': {
            'Heart Rate': 155,
            'Oxygen Saturation': 78.56090943185983,
            'Body Temperature': 40.285152382422306,
            'Systolic Blood Pressure': 203,
            'Diastolic Blood Pressure': 115,
            'Respiratory Rate': 40,
            'Derived_HRV': 0.00639548753552,
            'Derived_MAP': 144.158009238312
        },
        'explainability': {
            'contributing_factors': [
                'Heart Rate elevated',
                'Oxygen saturation decreased',
                'Body temperature elevated'
            ],
            'primary_contributor': 'Systolic Blood Pressure',
            'primary_percentage': 28.3
        },
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    # Send test email
    email_system.send_alert(test_data)

if __name__ == "__main__":
    print("\n" + "=" * 80)
    print(" EMAIL ALERT SYSTEM - TEST")
    print("=" * 80)
    send_test_email()
