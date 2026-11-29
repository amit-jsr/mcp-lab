"""FastAPI app: REST API + serves the UI.

Run:   uvicorn app.main:app --reload --port 8000
UI:    http://localhost:8000
Docs:  http://localhost:8000/docs
"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app import services
from app.database import init_db
from app.router import router

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="Notely", version="0.1.0", lifespan=lifespan)

# Only needed if the UI is served from a different origin (e.g. a Vite dev server)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# Map domain errors to HTTP once, instead of try/except in every route
@app.exception_handler(services.NotFound)
async def _not_found(_: Request, exc: services.NotFound):
    return JSONResponse({"detail": str(exc)}, status_code=404)


@app.exception_handler(services.Conflict)
async def _conflict(_: Request, exc: services.Conflict):
    return JSONResponse({"detail": str(exc)}, status_code=409)


app.include_router(router)

# ---------- UI ----------
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(STATIC_DIR / "index.html")
