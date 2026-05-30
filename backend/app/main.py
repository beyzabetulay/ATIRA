from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from app.core.config import get_settings
from app.core.database import async_session
from app.core.security import hash_password
from app.models.user import User
from app.models.enums import UserRole
from app.api.v1 import health, auth

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup: seed admin user if not exists ──
    async with async_session() as db:
        result = await db.execute(select(User).where(User.email == settings.ADMIN_EMAIL))
        if result.scalar_one_or_none() is None:
            admin = User(
                email=settings.ADMIN_EMAIL,
                password_hash=hash_password(settings.ADMIN_PASSWORD),
                full_name=settings.ADMIN_NAME,
                role=UserRole.ADMIN,
            )
            db.add(admin)
            await db.commit()
            print(f"✅ Admin user created: {settings.ADMIN_EMAIL}")
        else:
            print(f"ℹ️  Admin user exists: {settings.ADMIN_EMAIL}")
    yield
    # ── Shutdown ──
    print("👋 ATIRA shutting down")


app = FastAPI(
    title="ATIRA — Automotive Threat Intelligence & Risk Assessment",
    description=(
        "End-to-end cybersecurity intelligence platform for the automotive sector. "
        "Implements ISO/SAE 21434 TARA methodology with UNECE R155 compliance mapping."
    ),
    version=settings.APP_VERSION,
    docs_url="/api/v1/docs",
    openapi_url="/api/v1/openapi.json",
    lifespan=lifespan,
)

# ── CORS ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Lock down in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ──
app.include_router(health.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")


@app.get("/", include_in_schema=False)
async def root():
    return {
        "name": "ATIRA",
        "version": settings.APP_VERSION,
        "docs": "/api/v1/docs",
    }
