from fastapi import APIRouter

from app.api.v1 import admissions, auth, beds, health, patients, reports

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(reports.router)
api_router.include_router(patients.router)
api_router.include_router(beds.router)
api_router.include_router(admissions.router)
