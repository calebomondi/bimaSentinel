from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db.database import get_db
from backend.db.models import Claim, Document
from backend.services.agent_service import run_investigation

router = APIRouter(prefix="/api/claims", tags=["investigation"])


@router.post("/{claim_id}/investigate")
async def start_investigation(claim_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Claim).where(Claim.id == claim_id))
    claim = result.scalar_one_or_none()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    if claim.status not in ("pending", "completed"):
        raise HTTPException(status_code=409, detail=f"Claim status is {claim.status}; cannot start investigation")

    claim.status = "investigating"
    await db.commit()

    return {"claim_id": claim_id, "status": "investigating"}


@router.get("/{claim_id}/stream")
async def stream_investigation(claim_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Claim).where(Claim.id == claim_id))
    claim = result.scalar_one_or_none()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")

    # Load uploaded document paths
    doc_result = await db.execute(
        select(Document).where(Document.claim_id == claim_id)
    )
    docs = doc_result.scalars().all()

    claim_dict = {
        "id": claim.id,
        "vehicle_registration": claim.vehicle_registration,
        "customer_id": claim.customer_id,
        "policy_number": claim.policy_number,
        "documents_submitted": claim.documents_submitted or [],
        "police_report_number": claim.police_report_number or "",
        "incident_date": claim.incident_date or "",
        "damage_description": claim.damage_description or "",
        "claim_amount": claim.claim_amount or 0.0,
        "customer_name": claim.customer_name or "",
        "customer_email": claim.customer_email or "",
        "customer_phone": claim.customer_phone or "",
        "uploaded_document_paths": [d.stored_path for d in docs],
        "uploaded_document_types": [d.doc_type for d in docs],
    }

    return StreamingResponse(
        run_investigation(claim_dict),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
