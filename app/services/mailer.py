import smtplib, ssl, mimetypes, os
from email.message import EmailMessage
from typing import List
from app.config import settings

def _smtp_send(msg: EmailMessage):
    context = ssl.create_default_context()
    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as s:
        s.starttls(context=context)
        s.login(settings.SMTP_GMAIL_ADDRESS, settings.SMTP_GMAIL_APP_PASSWORD)
        s.send_message(msg)

def send_text(to: List[str] | str, subject: str, body: str, reply_to: str | None = None, attachments: list[str] = None):
    if isinstance(to, str):
        to = [to]
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = settings.SMTP_GMAIL_ADDRESS
    msg["To"] = ", ".join(to)
    if reply_to:
        msg["Reply-To"] = reply_to
    msg.set_content(body)

    for path in attachments or []:
        with open(path, "rb") as f:
            data = f.read()
        ctype, _ = mimetypes.guess_type(path)
        maintype, subtype = (ctype or "application/octet-stream").split("/", 1)
        msg.add_attachment(data, maintype=maintype, subtype=subtype, filename=os.path.basename(path))

    _smtp_send(msg)

def send_invite(to: str, invite_url: str, task_title: str, reply_to: str | None):
    body = f"Please sign the document: {task_title}\nLink: {invite_url}\nThis link expires in 48 hours."
    send_text(to, f"Signature Request: {task_title}", body, reply_to=reply_to)

def send_final(to: list[str], task_id: int, final_pdf: str, audit_json: str, reply_to: str | None):
    body = "Completed document and audit log attached."
    send_text(to, f"Completed Document #{task_id}", body, reply_to=reply_to, attachments=[final_pdf, audit_json])
