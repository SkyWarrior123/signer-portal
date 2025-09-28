from fastapi import APIRouter, WebSocket

router = APIRouter()

@router.websocket("/ws")
async def ws(ws: WebSocket):
    await ws.accept()
    try:
        while True:
            await ws.receive_text()
            await ws.send_text("ok")
    except Exception:
        pass
