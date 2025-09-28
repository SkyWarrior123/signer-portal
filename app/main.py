from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.responses import HTMLResponse
from starlette.middleware.cors import CORSMiddleware

from app.api import routes_tasks, routes_sign, routes_files, routes_events

app = FastAPI(title="Paired-PDF Signer", version="0.1.0")

# Allow dashboard JS to fetch APIs
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

# Mount static + templates
app.mount("/static", StaticFiles(directory="app/web/static"), name="static")
templates = Jinja2Templates(directory="app/web/templates")

# Routers
app.include_router(routes_tasks.router, prefix="/api/tasks", tags=["tasks"])
app.include_router(routes_sign.router, tags=["sign"])
app.include_router(routes_files.router, prefix="/api/files", tags=["files"])
app.include_router(routes_events.router, tags=["events"])

@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.on_event("startup")
def ensure_storage():
    import os
    for d in ("uploads", "working", "final", "audit"):
        os.makedirs(f"./storage/{d}", exist_ok=True)
