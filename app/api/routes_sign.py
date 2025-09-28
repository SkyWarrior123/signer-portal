from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.db import models
from app.schemas.signing import SignatureSubmission
from app.services import tokens, pdf_stamp, pdf_crypto, storage
import json, os

router = APIRouter()

@router.get("/s/{token}", response_class=HTMLResponse)
def sign_page(token: str):
    try:
        _ = tokens.validate_invite_token(token)
    except Exception:
        return HTMLResponse("<h1>Link invalid or expired.</h1>", status_code=400)

    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"/><title>Sign</title>
<style>body{{font-family:Arial, sans-serif;margin:20px}} #c{{border:1px solid #ccc}}</style></head>
<body>
  <h1>Sign Document</h1>
  <p>Draw signature below or type it.</p>
  <canvas id="c" width="500" height="150"></canvas><br/>
  <button onclick="clearPad()">Clear</button>
  <div><input id="typed" placeholder="Type your name"></div>
  <button onclick="submitSig()">Submit</button>
  <script src="/static/js/signature_pad.min.js"></script>
  <script>
    const pad = new SignaturePad(document.getElementById('c'));
    function clearPad(){{pad.clear();}}
    async function submitSig(){{
      const typed = document.getElementById('typed').value;
      const img = pad.isEmpty() ? null : pad.toDataURL();
      const payload = {{signature_image: img, typed_name: typed, use_pades: false}};
      const r = await fetch('/api/sign/{token}', {{
        method:'POST', headers:{{'Content-Type':'application/json'}}, body:JSON.stringify(payload)
      }});
      if (r.ok) alert('Submitted'); else alert(await r.text());
    }}
  </script>
</body></html>"""
    return HTMLResponse(html)

@router.post("/api/sign/{token}")
def submit_signature(token: str, payload: SignatureSubmission, db: Session = Depends(SessionLocal)):
    # Validate but consume only after successful processing
    try:
        data = tokens.validate_invite_token(token)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    task_id = data["task"]; signer_order = data["signer"]
    task = db.query(models.SignTask).get(task_id)
    if not task:
        raise HTTPException(404, "Task not found")

    signer = db.query(models.Signer).filter_by(task_id=task.id, signer_order=signer_order).first()
    field = db.query(models.Field).filter_by(task_id=task.id, signer_id=signer.id).first()
    if not signer or not field:
        raise HTTPException(404, "Signer/field missing")

    if task.status == "pending_first":
        input_pdf = task.document.file_path
        output_pdf = storage.safe_path("working", f"task_{task.id}_signed1.pdf")
    elif task.status in ("signed_first", "pending_second", "pending_first"):  # tolerate 'signed_first'
        input_pdf = storage.safe_path("working", f"task_{task.id}_signed1.pdf")
        output_pdf = storage.safe_path("final", f"task_{task.id}_final.pdf")
    else:
        raise HTTPException(400, "Invalid state")

    # Apply signature
    if task.signature_mode == "pades" or payload.use_pades:
        pdf_crypto.sign_pades(input_pdf, output_pdf, field.__dict__, signer.name or signer.email, appearance_img=None)
    else:
        image_b64 = payload.signature_image if payload.signature_image else None
        typed = payload.typed_name if payload.typed_name else None
        if not image_b64 and not typed:
            raise HTTPException(400, "Provide drawn or typed signature")
        pdf_stamp.stamp(input_pdf, output_pdf, field.__dict__, image_b64, typed, font_path=None)

    # Mark token consumed
    tokens.consume_token(token)

    # Update state
    signer.completed = True
    if task.status == "pending_first":
        task.status = "pending_second"
    else:
        task.status = "completed"
        # simple audit file
        audit_path = storage.safe_path("audit", f"task_{task.id}_audit.json")
        with open(audit_path, "w") as f:
            json.dump([{"event": "completed"}], f)
    db.commit()

    return {"ok": True}
