import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

def send_email(to_email, subject, body):
    """
    Sends a personalized email via SMTP.
    """
    host = os.getenv("EMAIL_HOST")
    port = int(os.getenv("EMAIL_PORT", 587))
    user = os.getenv("EMAIL_USER")
    password = os.getenv("EMAIL_PASS")

    if not all([host, user, password]):
        return False, "SMTP configuration missing in .env"

    try:
        msg = MIMEMultipart()
        msg['From'] = user
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP(host, port)
        server.starttls()
        server.login(user, password)
        server.send_message(msg)
        server.quit()
        return True, "Email sent successfully"
    except Exception as e:
        return False, str(e)

def send_instagram_dm(target_username, message):
    """
    Sends an Instagram DM using Instagrapi.
    NOTE: Requires a valid IG account in .env.
    """
    from instagrapi import Client
    
    username = os.getenv("IG_USERNAME")
    password = os.getenv("IG_PASSWORD")

    if not username or not password:
        return False, "Instagram credentials missing in .env"

    try:
        cl = Client()
        cl.login(username, password)
        
        # Get user ID from username
        user_id = cl.user_id_from_username(target_username)
        
        # Send direct message
        cl.direct_send(message, [user_id])
        return True, "DM sent successfully"
    except Exception as e:
        return False, str(e)

if __name__ == "__main__":
    # Test (Disabled by default to avoid accidental sends)
    # success, msg = send_email("test@example.com", "Collab Inquiry", "Hello!")
    # print(success, msg)
    pass
