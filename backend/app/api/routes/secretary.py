import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException, Query
from sqlmodel import select

from app.api.deps import CurrentUser, SecretaryUser, SessionDep
from app.models import (
    Protocol,
    ProtocolPublic,
    ProtocolStatus,
    ProtocolSubmission,
    ProtocolsPublic,
    ReviewAssignment,
    ReviewType,
    User,
    UserRole,
)

router = APIRouter(prefix="/secretary", tags=["secretary"])


@router.get("/screening-queue", response_model=ProtocolsPublic)
def get_screening_queue(
    session: SessionDep,
    current_user: SecretaryUser,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> ProtocolsPublic:
    """รายการโครงการรอเลขาตรวจ (SUBMITTED หรือ RESUBMITTED)"""
    statement = (
        select(Protocol)
        .where(Protocol.status.in_([ProtocolStatus.SUBMITTED, ProtocolStatus.RESUBMITTED]))
        .offset(skip)
        .limit(limit)
        .order_by(Protocol.created_at.desc())
    )
    protocols = session.exec(statement).all()
    return ProtocolsPublic(data=protocols, count=len(protocols))


@router.post("/{protocol_id}/screen", response_model=ProtocolPublic)
def screen_protocol(
    protocol_id: uuid.UUID,
    session: SessionDep,
    current_user: SecretaryUser,
    approved: bool,
    note: str | None = None,
) -> Protocol:
    """
    เลขาตรวจเอกสาร:
    - approved=True → SUBMITTED/RESUBMITTED → UNDER_REVIEW
    - approved=False → SUBMITTED/RESUBMITTED → REVISION_REQUIRED + หมายเหตุ
    """
    protocol = session.get(Protocol, protocol_id)
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    if protocol.status not in [ProtocolStatus.SUBMITTED, ProtocolStatus.RESUBMITTED]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot screen protocol with status {protocol.status}",
        )
    if approved:
        protocol.status = ProtocolStatus.UNDER_REVIEW
    else:
        protocol.status = ProtocolStatus.REVISION_REQUIRED
        latest_submission = session.exec(
            select(ProtocolSubmission)
            .where(ProtocolSubmission.protocol_id == protocol_id)
            .order_by(ProtocolSubmission.submission_no.desc())
        ).first()
        if latest_submission and note:
            latest_submission.revision_source = "SCREENING"
            latest_submission.revision_note = note
    session.add(protocol)
    session.commit()
    session.refresh(protocol)
    return protocol


@router.post("/{protocol_id}/assign", response_model=ProtocolPublic)
def assign_reviewers(
    protocol_id: uuid.UUID,
    session: SessionDep,
    current_user: SecretaryUser,
    reviewer_ids: list[uuid.UUID],
    review_type: ReviewType = ReviewType.EXPEDITED,
) -> Protocol:
    """มอบหมายกรรมการ + ประเภทการพิจารณา (EXPEDITED/FULL_BOARD)"""
    protocol = session.get(Protocol, protocol_id)
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    if protocol.status != ProtocolStatus.UNDER_REVIEW:
        raise HTTPException(
            status_code=400,
            detail="Protocol must be UNDER_REVIEW to assign reviewers",
        )
    for rid in reviewer_ids:
        reviewer = session.get(User, rid)
        if not reviewer or reviewer.role != UserRole.REVIEWER:
            raise HTTPException(status_code=400, detail=f"User {rid} is not a reviewer")
        existing = session.exec(
            select(ReviewAssignment).where(
                ReviewAssignment.protocol_id == protocol_id,
                ReviewAssignment.reviewer_id == rid,
            )
        ).first()
        if not existing:
            assignment = ReviewAssignment(
                protocol_id=protocol_id,
                reviewer_id=rid,
                review_type=review_type,
            )
            session.add(assignment)
    session.commit()
    session.refresh(protocol)
    return protocol


@router.get("/dashboard", response_model=dict)
def get_secretary_dashboard(
    session: SessionDep,
    current_user: SecretaryUser,
) -> dict:
    """สถิติภาพรวมสำหรับเลขา"""
    total = session.exec(select(Protocol)).all()
    by_status = {}
    for p in total:
        by_status[p.status.value] = by_status.get(p.status.value, 0) + 1
    screening_queue = session.exec(
        select(Protocol).where(
            Protocol.status.in_([ProtocolStatus.SUBMITTED, ProtocolStatus.RESUBMITTED])
        )
    ).all()
    return {
        "total": len(total),
        "by_status": by_status,
        "screening_queue_count": len(screening_queue),
    }
