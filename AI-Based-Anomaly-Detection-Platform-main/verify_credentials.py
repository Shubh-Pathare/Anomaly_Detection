"""
Credential Verification Script
Tests PostgreSQL and Email configurations
"""
import os
import psycopg
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()

def test_database():
    print("\n🔍 Testing PostgreSQL Connection...")
    try:
        conn = psycopg.connect(
            host=os.getenv('DB_HOST'),
            port=os.getenv('DB_PORT'),
            dbname=os.getenv('DB_NAME'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD')
        )
        print("✅ Database connection successful!")
        
        # Test query
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()
        print(f"   PostgreSQL version: {version[0][:50]}...")
        
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def test_email():
    print("\n📧 Testing Email Configuration...")
    try:
        sender = os.getenv('EMAIL_SENDER')
        password = os.getenv('EMAIL_PASSWORD')
        recipient = os.getenv('EMAIL_RECIPIENT')
        
        msg = MIMEText("Test email from Healthcare Anomaly Detection System!")
        msg['Subject'] = "Test Email - System Verification"
        msg['From'] = sender
        msg['To'] = recipient
        
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender, password)
        server.send_message(msg)
        server.quit()
        
        print("✅ Email sent successfully!")
        print(f"   From: {sender}")
        print(f"   To: {recipient}")
        return True
    except Exception as e:
        print(f"❌ Email test failed: {e}")
        print("\n   Possible issues:")
        print("   - Using regular Gmail password instead of App Password")
        print("   - 2-Step Verification not enabled")
        print("   - App Password not generated")
        print("\n   Follow these steps:")
        print("   1. Enable 2FA: https://myaccount.google.com/security")
        print("   2. Generate App Password: https://myaccount.google.com/apppasswords")
        return False

def main():
    print("=" * 60)
    print("  CREDENTIALS VERIFICATION")
    print("=" * 60)
    
    db_ok = test_database()
    email_ok = test_email()
    
    print("\n" + "=" * 60)
    if db_ok and email_ok:
        print("✅ ALL CREDENTIALS VERIFIED!")
        print("=" * 60)
        print("\nYou're ready to proceed with development! 🚀")
    else:
        print("❌ SOME CREDENTIALS FAILED")
        print("=" * 60)
        print("\nPlease fix the issues above before continuing.")
    
if __name__ == "__main__":
    main()
