from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session
from datetime import datetime
from app.config import settings
from app.db.session import SessionLocal
from app.db import models
from app.schemas.tasks import TaskCreate, TaskSummary
from app.services import storage
from app.services import notifier

router = APIRouter()

@router.get("", response_model=list[TaskSummary])
def list_tasks(db: Session = Depends(SessionLocal)):
    tasks = db.query(models.SignTask).order_by(models.SignTask.id.desc()).all()
    return [
        TaskSummary(
            id=t.id,
            status=t.status,
            mediation_mode=t.mediation_mode,
            signature_mode=t.signature_mode,
            created_at=t.created_at.isoformat(),
        )
        for t in tasks
    ]

@router.post("", response_model=TaskSummary)
def create_task(task: TaskCreate, file: UploadFile = File(...), db: Session = Depends(SessionLocal)):
    ctype = (file.content_type or "").lower()
    if ctype not in ("application/pdf", "application/octet-stream"):
        raise HTTPException(status_code=400, detail="PDF required")

    data = file.file.read()
    if len(data) > settings.MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large")

    from io import BytesIO
    file.file = BytesIO(data)
    path, h = storage.save_upload(file)

    doc = models.Document(file_name=file.filename, file_path=path, file_hash=h)
    db.add(doc); db.flush()

    t = models.SignTask(
        document_id=doc.id,
        mediation_mode=task.mediation_mode,
        signature_mode=task.signature_mode,
        status="pending_first",
        created_at=datetime.utcnow(),
    )
    db.add(t); db.flush()

    # Create signers
    for s in task.signers:
        db.add(models.Signer(task_id=t.id, email=s.email, name=s.name, signer_order=s.order))
    db.flush()

    # Map fields to signer order by index (fields[0] -> order 1, fields[1] -> order 2)
    for idx, f in enumerate(task.fields, start=1):
        signer = db.query(models.Signer).filter_by(task_id=t.id, signer_order=idx).first()
        if not signer:
            raise HTTPException(400, "Signer field mapping error")
        db.add(models.Field(
            task_id=t.id, signer_id=signer.id,
            page=f.page, x=f.x, y=f.y, width=f.width, height=f.height
        ))

    db.commit()

    # Send first invite
    first = db.query(models.Signer).filter_by(task_id=t.id, signer_order=1).first()
    notifier.invite_first(t.id, first.email, creator_email=None)

    return TaskSummary(
        id=t.id,
        status=t.status,
        mediation_mode=t.mediation_mode,
        signature_mode=t.signature_mode,
        created_at=t.created_at.isoformat(),
    )
