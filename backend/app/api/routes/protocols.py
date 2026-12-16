import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException, Query
from sqlmodel import select

from app.api.deps import ResearcherUser, SessionDep
from app.models import (
    Document,
    Protocol,
    ProtocolCreate,
    ProtocolPublic,
    ProtocolStatus,
    ProtocolSubmission,
    ProtocolsPublic,
    ProtocolUpdate,
)

router = APIRouter(prefix="/protocols", tags=["protocols"])


@router.get("/", response_model=ProtocolsPublic)
def get_protocols(
    session: SessionDep,
    current_user: ResearcherUser,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    status_filter: ProtocolStatus | None = None,
) -> ProtocolsPublic:
    """รายการโครงการของนักวิจัย (กรองตาม status ได้)"""
    statement = select(Protocol).where(Protocol.owner_id == current_user.id)
    if status_filter:
        statement = statement.where(Protocol.status == status_filter)
    statement = statement.offset(skip).limit(limit).order_by(Protocol.created_at.desc())
    protocols = session.exec(statement).all()
    return ProtocolsPublic(data=protocols, count=len(protocols))


@router.get("/{protocol_id}", response_model=ProtocolPublic)
def get_protocol(
    protocol_id: uuid.UUID,
    session: SessionDep,
    current_user: ResearcherUser,
) -> Protocol:
    """ดูรายละเอียดโครงการ (เฉพาะเจ้าของ)"""
    protocol = session.get(Protocol, protocol_id)
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    if protocol.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this protocol")
    return protocol


@router.get("/{protocol_id}/detail", response_model=dict)
def get_protocol_detail(
    protocol_id: uuid.UUID,
    session: SessionDep,
    current_user: ResearcherUser,
) -> dict:
    """ดูรายละเอียดครบ (protocol + submissions + documents)"""
    protocol = session.get(Protocol, protocol_id)
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    if protocol.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    submissions = session.exec(
        select(ProtocolSubmission)
        .where(ProtocolSubmission.protocol_id == protocol_id)
        .order_by(ProtocolSubmission.submission_no.desc())
    ).all()
    result = {"protocol": protocol, "submissions": []}
    for sub in submissions:
        documents = session.exec(
            select(Document).where(Document.submission_id == sub.id)
        ).all()
        result["submissions"].append({"submission": sub, "documents": documents})
    return result


@router.post("/", response_model=ProtocolPublic, status_code=201)
def create_protocol(
    protocol_in: ProtocolCreate,
    session: SessionDep,
    current_user: ResearcherUser,
) -> Protocol:
    """สร้างโครงการใหม่ (DRAFT)"""
    data = protocol_in.model_dump(exclude={"owner_id", "status"})
    protocol = Protocol(
        **data,
        owner_id=current_user.id,
        status=ProtocolStatus.DRAFT,
    )
    session.add(protocol)
    session.commit()
    session.refresh(protocol)
    return protocol


@router.patch("/{protocol_id}", response_model=ProtocolPublic)
def update_protocol(
    protocol_id: uuid.UUID,
    protocol_in: ProtocolUpdate,
    session: SessionDep,
    current_user: ResearcherUser,
) -> Protocol:
    """แก้ไขโครงการ (DRAFT เท่านั้น)"""
    protocol = session.get(Protocol, protocol_id)
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    if protocol.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if protocol.status != ProtocolStatus.DRAFT:
        raise HTTPException(status_code=400, detail="Can only update DRAFT protocols")
    update_data = protocol_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(protocol, field, value)
    protocol.last_saved_at = datetime.now()
    session.add(protocol)
    session.commit()
    session.refresh(protocol)
    return protocol


@router.delete("/{protocol_id}", status_code=204)
def delete_protocol(
    protocol_id: uuid.UUID,
    session: SessionDep,
    current_user: ResearcherUser,
) -> None:
    """ลบโครงการ (DRAFT เท่านั้น)"""
    protocol = session.get(Protocol, protocol_id)
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    if protocol.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if protocol.status != ProtocolStatus.DRAFT:
        raise HTTPException(status_code=400, detail="Can only delete DRAFT protocols")
    session.delete(protocol)
    session.commit()


@router.post("/{protocol_id}/submit", response_model=ProtocolPublic)
def submit_protocol(
    protocol_id: uuid.UUID,
    session: SessionDep,
    current_user: ResearcherUser,
) -> Protocol:
    """ยื่นโครงการ (DRAFT → SUBMITTED)"""
    protocol = session.get(Protocol, protocol_id)
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    if protocol.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if protocol.status != ProtocolStatus.DRAFT:
        raise HTTPException(status_code=400, detail="Can only submit DRAFT protocols")
    # TODO (Phase 2B.1): generate IRB number + create submission + file upload
    protocol.status = ProtocolStatus.SUBMITTED
    session.add(protocol)
    session.commit()
    session.refresh(protocol)
    return protocol


@router.post("/{protocol_id}/resubmit", response_model=ProtocolPublic)
def resubmit_protocol(
    protocol_id: uuid.UUID,
    session: SessionDep,
    current_user: ResearcherUser,
) -> Protocol:
    """ยื่นแก้ไข (REVISION_REQUIRED → RESUBMITTED)"""
    protocol = session.get(Protocol, protocol_id)
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    if protocol.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if protocol.status != ProtocolStatus.REVISION_REQUIRED:
        raise HTTPException(
            status_code=400, detail="Can only resubmit REVISION_REQUIRED protocols"
        )
    # TODO (Phase 2B.1): create new submission folder (S02_resub, ...)
    protocol.status = ProtocolStatus.RESUBMITTED
    session.add(protocol)
    session.commit()
    session.refresh(protocol)
    return protocol


@router.post("/{protocol_id}/save-draft", response_model=ProtocolPublic)
def save_draft(
    protocol_id: uuid.UUID,
    protocol_in: ProtocolUpdate,
    session: SessionDep,
    current_user: ResearcherUser,
) -> Protocol:
    """Auto-save แบบร่าง (DRAFT เท่านั้น)"""
    protocol = session.get(Protocol, protocol_id)
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    if protocol.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if protocol.status != ProtocolStatus.DRAFT:
        raise HTTPException(status_code=400, detail="Can only save DRAFT protocols")
    update_data = protocol_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(protocol, field, value)
    protocol.last_saved_at = datetime.now()
    session.add(protocol)
    session.commit()
    session.refresh(protocol)
    return protocol