from fastapi import APIRouter
from fastapi.responses import FileResponse
from app.services import storage
import os

router = APIRouter()

@router.get("/tasks/{task_id}/final")
def get_final(task_id: int):
    path = storage.safe_path("final", f"task_{task_id}_final.pdf")
    if not os.path.exists(path):
        return {"detail": "not ready"}
    return FileResponse(path, media_type="application/pdf", filename=f"task_{task_id}_final.pdf")
