import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from notification_service import send_email_notification, send_whatsapp_notification

print("--- Testing Email Notification ---")
email_success = send_email_notification(
    to_email="ayushjog1307@gmail.com",
    subject="Direct SMTP Test",
    text_content="This is a test email to verify SMTP configuration."
)
print("Email Status:", email_success)

print("\n--- Testing WhatsApp Notification ---")
whatsapp_success = send_whatsapp_notification(
    to_phone="7355469466",
    message_body="This is a test WhatsApp message to verify Twilio configuration."
)
print("WhatsApp Status:", whatsapp_success)
