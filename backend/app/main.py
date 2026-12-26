from fastapi import APIRouter, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session
import redis

from app.api.routers import analytics, auth, reports, work_orders
from app.core.config import get_settings
from app.core.database import get_db
from app.core.storage import storage

settings = get_settings()
app = FastAPI_app = None


def create_app():
    from fastapi import FastAPI

    application = FastAPI(title="RoadWatch API", version="1.0.0")
    application.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    health_router = APIRouter(prefix="/api/v1", tags=["health"])

    @health_router.get("/health")
    def health(db: Session = Depends(get_db)):
        postgis_ver = None
        db_ok = False
        try:
            postgis_ver = db.scalar(text("SELECT PostGIS_Version()"))
            db_ok = True
        except Exception:
            db_ok = False

        redis_ok = False
        try:
            r = redis.from_url(settings.redis_url, socket_connect_timeout=2)
            redis_ok = bool(r.ping())
        except Exception:
            redis_ok = False

        minio_ok = storage.ping()
        payload = {
            "status": "ok" if (db_ok and redis_ok and minio_ok) else "degraded",
            "service": "roadwatch-api",
            "dependencies": {
                "database": "up" if db_ok else "down",
                "postgis": postgis_ver,
                "redis": "up" if redis_ok else "down",
                "minio": "up" if minio_ok else "down",
            },
        }
        return JSONResponse(status_code=200 if db_ok else 503, content=payload)

    application.include_router(health_router)
    application.include_router(auth.router, prefix="/api/v1")
    application.include_router(reports.router, prefix="/api/v1")
    application.include_router(work_orders.router, prefix="/api/v1")
    application.include_router(analytics.router, prefix="/api/v1")
    return application


app = create_app()
