from pathlib import Path

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.staticfiles import StaticFiles

from src.api.routes import router
from src.core.config import settings
from src.db.database import Base, engine


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="QLEAP API for support, bug intelligence, feedback, roadmap, and SmartFix AI.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.web_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=settings.gzip_minimum_size)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.trusted_hosts)


@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Cache-Control"] = "no-store"
    return response


app.include_router(router)

root = Path(__file__).resolve().parents[3]
web_dist = root / "web-app" / "dist"
portal_dist = root / "portal" / "dist"
widget_dist = root / "widget" / "dist"

if portal_dist.exists():
    app.mount("/portal", StaticFiles(directory=portal_dist, html=True), name="portal")
if widget_dist.exists():
    app.mount("/widget", StaticFiles(directory=widget_dist, html=True), name="widget")
if web_dist.exists():
    app.mount("/", StaticFiles(directory=web_dist, html=True), name="web")
