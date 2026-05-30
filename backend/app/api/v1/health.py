from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as aioredis

from app.core.config import get_settings
from app.core.database import get_db

router = APIRouter(tags=["Health"])
settings = get_settings()


@router.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    health = {
        "status": "ok",
        "version": settings.APP_VERSION,
        "database": "disconnected",
        "redis": "disconnected",
    }

    # Check DB
    try:
        await db.execute(text("SELECT 1"))
        health["database"] = "connected"
    except Exception as e:
        health["status"] = "degraded"
        health["database"] = f"error: {str(e)[:100]}"

    # Check Redis
    try:
        r = aioredis.from_url(settings.REDIS_URL)
        await r.ping()
        await r.close()
        health["redis"] = "connected"
    except Exception as e:
        health["status"] = "degraded"
        health["redis"] = f"error: {str(e)[:100]}"

    return health
