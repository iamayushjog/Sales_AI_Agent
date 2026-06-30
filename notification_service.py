# notification_service.py
# Utility service to send Email (SMTP) and WhatsApp (Twilio API) notifications.

import os
import smtplib
import threading
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from twilio.rest import Client
from dotenv import load_dotenv

load_dotenv()

# ----------------------------------------------------------------------
# 1. CORE NOTIFICATION ENGINE
# ----------------------------------------------------------------------

def send_email_notification(to_email: str, subject: str, text_content: str) -> bool:
    """
    Sends an email using configured SMTP settings.
    Converts line breaks in text_content to HTML breaks.
    """
    sender_email = os.getenv("SENDER_EMAIL")
    sender_password = os.getenv("SENDER_PASSWORD")
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = os.getenv("SMTP_PORT", "587")

    # Guard clause for empty/placeholder config
    if not sender_email or not sender_password:
        print("[notification_service] SMTP email skipped: SENDER_EMAIL or SENDER_PASSWORD not set.")
        return False
    if "your_email_app_password" in sender_password or "ankit123" in sender_email and "your_email_app_password" in sender_password:
        print("[notification_service] SMTP email skipped: Using default password placeholder.")
        return False

    try:
        smtp_port = int(smtp_port)
    except ValueError:
        smtp_port = 587

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = to_email
    msg['Subject'] = subject

    # Wrap the text in simple HTML formatting
    html_content = f"""
    <html>
      <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 8px;">
          <h2 style="color: #4A154B; border-bottom: 2px solid #4A154B; padding-bottom: 10px;">Booking Update</h2>
          <p style="white-space: pre-line;">{text_content}</p>
          <hr style="border: 0; border-top: 1px solid #eee; margin: 20px 0;">
          <p style="font-size: 0.85em; color: #777; text-align: center;">This is an automated notification from Naman Darshan.</p>
        </div>
      </body>
    </html>
    """
    msg.attach(MIMEText(html_content, 'html'))

    try:
        print(f"[notification_service] Connecting to SMTP server {smtp_server}:{smtp_port}...")
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, to_email, msg.as_string())
        server.quit()
        print(f"[notification_service] Email successfully sent to {to_email}")
        return True
    except Exception as e:
        print(f"[notification_service] SMTP error occurred: {e}")
        return False


def send_whatsapp_notification(to_phone: str, message_body: str) -> bool:
    """
    Sends a WhatsApp message using Twilio's API.
    Handles E.164 phone formatting.
    """
    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")
    from_whatsapp = os.getenv("TWILIO_WHATSAPP_NUMBER")

    # Guard clause for empty/placeholder config
    if not account_sid or not auth_token or not from_whatsapp:
        print("[notification_service] WhatsApp skipped: TWILIO credentials or WHATSAPP_NUMBER not set.")
        return False
    if "your_twilio" in account_sid or "your_twilio" in auth_token or "your_twilio" in from_whatsapp:
        print("[notification_service] WhatsApp skipped: Twilio credentials are placeholder values.")
        return False

    # Format numbers to E.164 (+[country_code][number])
    # Assume +91 if number starts with 10 digits without prefix
    clean_phone = to_phone.strip().replace(" ", "").replace("-", "")
    if len(clean_phone) == 10 and clean_phone.isdigit():
        clean_phone = f"+91{clean_phone}"
    elif not clean_phone.startswith("+"):
        clean_phone = f"+{clean_phone}"

    to_recipient = f"whatsapp:{clean_phone}"
    from_sender = f"whatsapp:{from_whatsapp}" if not from_whatsapp.startswith("whatsapp:") else from_whatsapp

    try:
        print(f"[notification_service] Sending WhatsApp message to {clean_phone}...")
        client = Client(account_sid, auth_token)
        message = client.messages.create(
            body=message_body,
            from_=from_sender,
            to=to_recipient
        )
        print(f"[notification_service] WhatsApp successfully sent. SID: {message.sid}")
        return True
    except Exception as e:
        print(f"[notification_service] Twilio WhatsApp API error: {e}")
        return False


# ----------------------------------------------------------------------
# 2. ASYNCHRONOUS BACKGROUND WRAPPERS
# ----------------------------------------------------------------------

def send_notifications_async(email: str = None, phone: str = None, subject: str = "", message: str = ""):
    """
    Spawns background threads to send email and/or WhatsApp notifications
    so that calling execution path does not block on network requests.
    """
    if email and email.strip():
        threading.Thread(
            target=send_email_notification,
            args=(email.strip(), subject, message),
            name="EmailNotificationThread",
            daemon=True
        ).start()

    if phone and phone.strip():
        threading.Thread(
            target=send_whatsapp_notification,
            args=(phone.strip(), message),
            name="WhatsAppNotificationThread",
            daemon=True
        ).start()
