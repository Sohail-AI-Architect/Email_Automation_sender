import smtplib
import pandas as pd
from email.message import EmailMessage
import os
import mimetypes

from dotenv import load_dotenv
load_dotenv()

SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
# ------------------------------------
# ✅ Read Excel File
# ------------------------------------
data = pd.read_excel("data.xlsx")  # File same folder mein honi chahiye

# ------------------------------------
# ✅ Helper Function (Clean Empty Fields)
# ------------------------------------
def clean_field(value):
    if pd.isna(value):
        return ""
    return str(value).strip()

# ------------------------------------
# ✅ Function to Send Email
# ------------------------------------
def send_email(to, cc="", bcc="", subject="", body="", attachment=None):
    msg = EmailMessage()
    msg["From"] = SENDER_EMAIL

    to = clean_field(to)
    cc = clean_field(cc)
    bcc = clean_field(bcc)
    subject = clean_field(subject)

    if not to:
        print("⚠️ Skipped: Missing 'To' address.")
        return

    msg["To"] = to
    if cc:
        msg["Cc"] = cc
    if bcc:
        msg["Bcc"] = bcc
    msg["Subject"] = subject
    msg.set_content(str(body))

    # ------------------------------------
    # ✅ Handle Attachment (if any)
    # ------------------------------------
    if attachment and not pd.isna(attachment):
        attachment_path = str(attachment).strip()
        if os.path.exists(attachment_path):
            mime_type, _ = mimetypes.guess_type(attachment_path)
            main_type, sub_type = (mime_type.split('/', 1)
                                   if mime_type else ('application', 'octet-stream'))
            with open(attachment_path, 'rb') as f:
                msg.add_attachment(
                    f.read(),
                    maintype=main_type,
                    subtype=sub_type,
                    filename=os.path.basename(attachment_path)
                )
        else:
            print(f"⚠️ Attachment not found: {attachment_path}")

    # ------------------------------------
    # ✅ Send Email via SMTP
    # ------------------------------------
    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as smtp:
            smtp.starttls()
            smtp.login(SENDER_EMAIL, SENDER_PASSWORD)
            smtp.send_message(msg)
            print(f"✅ Email sent successfully to: {to}")
    except Exception as e:
        print(f"❌ Failed to send to {to}: {e}")

# ------------------------------------
# ✅ Loop Through Each Row in Excel
# ------------------------------------
for _, row in data.iterrows():
    send_email(
        to=row.get("To", ""),
        cc=row.get("CC", ""),
        bcc=row.get("BCC", ""),
        subject=row.get("Subject", ""),
        body=row.get("Body", ""),
        attachment=row.get("Attachment", "")
    )
