
import os
import secrets

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

from app.services.kubernetes import remediation


router = APIRouter(prefix="/remediation", tags=["Remediation"])


class ProposalRequest(BaseModel):
    action: str
    replicas: int | None = Field(default=None, ge=1, le=3)


def verify_approval_token(token: str | None):
    expected = os.getenv("OPSPILOT_APPROVAL_TOKEN")

    if not expected:
        raise HTTPException(
            status_code=503,
            detail="Remediation approval is not configured.",
        )

    if not token or not secrets.compare_digest(token, expected):
        raise HTTPException(
            status_code=401,
            detail="Invalid approval token.",
        )


@router.post("/proposals")
def create_remediation_proposal(
    request: ProposalRequest,
    x_approval_token: str | None = Header(default=None),
):
    verify_approval_token(x_approval_token)

    try:
        return remediation.create_proposal(
            action=request.action,
            replicas=request.replicas,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.get("/proposals")
def get_remediation_proposals(
    x_approval_token: str | None = Header(default=None),
):
    verify_approval_token(x_approval_token)
    return remediation.list_proposals()


@router.post("/proposals/{proposal_id}/approve")
def approve_remediation(
    proposal_id: str,
    x_approval_token: str | None = Header(default=None),
):
    verify_approval_token(x_approval_token)

    try:
        return remediation.approve_and_execute(proposal_id)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Remediation execution failed: {error}",
        )


@router.post("/proposals/{proposal_id}/reject")
def reject_remediation(
    proposal_id: str,
    x_approval_token: str | None = Header(default=None),
):
    verify_approval_token(x_approval_token)

    try:
        return remediation.reject_proposal(proposal_id)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.get("/audit")
def get_remediation_audit(
    x_approval_token: str | None = Header(default=None),
):
    verify_approval_token(x_approval_token)
    return remediation.list_audit_events()
