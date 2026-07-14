from fastapi import APIRouter

from app.api.v1 import (
    admin,
    admissions,
    ai,
    ambulances,
    appointments,
    auth,
    beds,
    clinical,
    documents,
    emergency,
    employees,
    equipment,
    facilities,
    finance,
    health,
    inventory,
    laboratory,
    patients,
    pharmacy,
    procurement,
    public_health,
    radiology,
    reports,
    surgery,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(reports.router)
api_router.include_router(patients.router)
api_router.include_router(beds.router)
api_router.include_router(admissions.router)
api_router.include_router(clinical.router)
api_router.include_router(appointments.router)
api_router.include_router(emergency.router)
api_router.include_router(pharmacy.router)
api_router.include_router(laboratory.router)
api_router.include_router(radiology.router)
api_router.include_router(surgery.router)
api_router.include_router(employees.router)
api_router.include_router(inventory.router)
api_router.include_router(procurement.router)
api_router.include_router(equipment.router)
api_router.include_router(facilities.router)
api_router.include_router(ambulances.router)
api_router.include_router(finance.router)
api_router.include_router(public_health.router)
api_router.include_router(documents.router)
api_router.include_router(ai.router)
api_router.include_router(admin.router)
