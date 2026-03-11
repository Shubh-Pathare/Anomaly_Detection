#!/bin/bash
# Quick Test - Email Alert System
# Activity 4.4 Email Configuration Test

echo "================================================================================================"
echo " ACTIVITY 4.4: EMAIL ALERT SYSTEM TEST"
echo "================================================================================================"
echo ""

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found!"
    echo ""
    echo "Creating .env from template..."
    cp .env.example .env
    echo "✅ Created .env file"
    echo ""
    echo "📝 Please edit .env and add your email credentials:"
    echo "   1. Open .env file: nano .env"
    echo "   2. Set SENDER_EMAIL to your Gmail address"
    echo "   3. Set SENDER_PASSWORD to your Gmail App Password"
    echo "   4. Set RECIPIENT_EMAILS to who should receive alerts"
    echo ""
    echo "🔐 Gmail App Password Setup:"
    echo "   1. Go to: https://myaccount.google.com/apppasswords"
    echo "   2. Select 'Mail' and 'Other (Custom name)'"
    echo "   3. Enter 'Healthcare Anomaly System'"
    echo "   4. Copy the 16-character password"
    echo ""
    read -p "Press Enter after configuring .env file..."
fi

echo ""
echo "================================================================================================"
echo " TESTING EMAIL CONFIGURATION"
echo "================================================================================================"
echo ""

# Activate virtual environment
source .venv/bin/activate

# Run email test
python email_alert_system.py

EXIT_CODE=$?

echo ""
echo "================================================================================================"

if [ $EXIT_CODE -eq 0 ]; then
    echo " ✅ EMAIL SYSTEM TEST COMPLETE"
    echo "================================================================================================"
    echo ""
    echo "Check your email inbox for the test alert!"
    echo ""
    echo "📧 Subject: 🚨 Critical Health Anomaly Detected - Patient P002"
    echo ""
    echo "Next steps:"
    echo "  1. ✅ Email system is configured and working"
    echo "  2. Run enhanced consumer: python streaming_consumer_enhanced.py"
    echo "  3. Run producer: python streaming_producer.py"
    echo "  4. Watch for HIGH severity alerts → emails will be sent automatically"
    echo ""
else
    echo " ❌ EMAIL SYSTEM TEST FAILED"
    echo "================================================================================================"
    echo ""
    echo "Common issues:"
    echo ""
    echo "1. Gmail App Password not set:"
    echo "   - Generate at: https://myaccount.google.com/apppasswords"
    echo "   - Use app password (NOT your Gmail password)"
    echo "   - Must have 2-Factor Authentication enabled"
    echo ""
    echo "2. .env file not configured:"
    echo "   - Edit .env file: nano .env"
    echo "   - Set SENDER_EMAIL, SENDER_PASSWORD, RECIPIENT_EMAILS"
    echo ""
    echo "3. SMTP connection blocked:"
    echo "   - Check firewall settings"
    echo "   - Verify port 587 is open"
    echo ""
fi

echo "================================================================================================"
