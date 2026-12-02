
from fastapi import FastAPI

from app.routes.alerts import router as alerts_router
from app.routes.remediation import router as remediation_router


app = FastAPI(
    title="OpsPilot",
    description="AI-powered Kubernetes Incident Diagnosis and Remediation Platform",
    version="0.2.0",
)


@app.get("/")
async def root():
    return {"message": "Welcome to OpsPilot"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


app.include_router(alerts_router)
app.include_router(remediation_router)
