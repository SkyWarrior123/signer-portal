from app.config import settings
from app.services import tokens, mailer, storage

def invite_first(task_id: int, first_email: str, creator_email: str | None):
    token = tokens.generate_invite_token(task_id, signer_order=1)
    url = f"{settings.PUBLIC_URL}/s/{token}"
    mailer.send_invite(first_email, url, f"Task #{task_id}", reply_to=creator_email or settings.SMTP_GMAIL_ADDRESS)

def invite_second(task_id: int, second_email: str, creator_email: str | None):
    token = tokens.generate_invite_token(task_id, signer_order=2)
    url = f"{settings.PUBLIC_URL}/s/{token}"
    mailer.send_invite(second_email, url, f"Task #{task_id}", reply_to=creator_email or settings.SMTP_GMAIL_ADDRESS)

def send_final(task_id: int, emails: list[str]):
    final_pdf = storage.safe_path("final", f"task_{task_id}_final.pdf")
    audit_json = storage.safe_path("audit", f"task_{task_id}_audit.json")
    mailer.send_final(emails, task_id, final_pdf, audit_json, reply_to=None)
