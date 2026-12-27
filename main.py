import os
import smtplib
import ssl
from email.message import EmailMessage
from mimetypes import guess_type
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv


def clean(value):
    return "" if pd.isna(value) else str(value).strip()


def deliver(message, attachment=""):
    sender = os.getenv("SENDER_EMAIL")
    password = os.getenv("SENDER_PASSWORD")
    host = os.getenv("SMTP_SERVER") or "smtp.gmail.com"
    port = int(os.getenv("SMTP_PORT") or "587")
    if not sender or not password or "@" not in message["To"]:
        raise ValueError("Configure the sender and provide a recipient address")
    message["From"] = sender
    if clean(attachment):
        path = Path(clean(attachment))
        mime = guess_type(path.name)[0] or "application/octet-stream"
        main_type, sub_type = mime.split("/", 1)
        message.add_attachment(path.read_bytes(), maintype=main_type,
                               subtype=sub_type, filename=path.name)
    context = ssl.create_default_context()
    if port == 465:
        client = smtplib.SMTP_SSL(host, port, context=context, timeout=30)
    else:
        client = smtplib.SMTP(host, port, timeout=30)
    with client as smtp:
        if port != 465:
            smtp.starttls(context=context)
        smtp.login(sender, password)
        smtp.send_message(message)


def send_email(to, cc="", bcc="", subject="", body="", attachment=None):
    message = EmailMessage()
    message["To"] = clean(to)
    for field, value in (("Cc", cc), ("Bcc", bcc), ("Subject", subject)):
        if clean(value):
            message[field] = clean(value)
    message.set_content(clean(body))
    deliver(message, attachment)


def main():
    load_dotenv()
    data = pd.read_excel(os.getenv("EXCEL_FILE") or "data.xlsx")
    for _, row in data.iterrows():
        send_email(row["To"], row.get("CC"), row.get("BCC"),
                   row.get("Subject"), row.get("Body"), row.get("Attachment"))


if __name__ == "__main__":
    main()
