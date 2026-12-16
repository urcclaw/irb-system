import uuid

from fastapi import APIRouter, HTTPException
from sqlmodel import select

from app.api.deps import ResearcherUser, SessionDep
from app.models import (
    Protocol,
    ProtocolStatus,
    ProtocolTeam,
    ProtocolTeamPublic,
    ProtocolTeamsPublic,
    User,
    UserRole,
)

router = APIRouter(prefix="/protocols/{protocol_id}/team", tags=["protocol-team"])


@router.get("", response_model=ProtocolTeamsPublic)
def get_team(
    protocol_id: uuid.UUID,
    session: SessionDep,
    current_user: ResearcherUser,
) -> ProtocolTeamsPublic:
    """ดูสมาชิกทีมวิจัยของโครงการ"""
    protocol = session.get(Protocol, protocol_id)
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    if protocol.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")
    members = session.exec(
        select(ProtocolTeam).where(ProtocolTeam.protocol_id == protocol_id)
    ).all()
    return ProtocolTeamsPublic(data=members, count=len(members))


@router.post("", response_model=ProtocolTeamPublic, status_code=201)
def add_team_member(
    protocol_id: uuid.UUID,
    user_id: uuid.UUID,
    role: str = "CO_INVESTIGATOR",
    session: SessionDep = None,
    current_user: ResearcherUser = None,
) -> ProtocolTeam:
    """เพิ่มสมาชิกทีมวิจัย"""
    protocol = session.get(Protocol, protocol_id)
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    if protocol.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")
    if protocol.status != ProtocolStatus.DRAFT:
        raise HTTPException(status_code=400, detail="Can only modify team of DRAFT protocols")
    member_user = session.get(User, user_id)
    if not member_user or member_user.role != UserRole.RESEARCHER:
        raise HTTPException(status_code=400, detail="User must be a RESEARCHER")
    existing = session.exec(
        select(ProtocolTeam).where(
            ProtocolTeam.protocol_id == protocol_id,
            ProtocolTeam.user_id == user_id,
        )
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already in team")
    team = ProtocolTeam(
        protocol_id=protocol_id,
        user_id=user_id,
        role=role,
    )
    session.add(team)
    session.commit()
    session.refresh(team)
    return team


@router.delete("/{user_id}", status_code=204)
def remove_team_member(
    protocol_id: uuid.UUID,
    user_id: uuid.UUID,
    session: SessionDep,
    current_user: ResearcherUser,
) -> None:
    """ลบสมาชิกทีมวิจัย"""
    protocol = session.get(Protocol, protocol_id)
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    if protocol.owner_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not authorized")
    if protocol.status != ProtocolStatus.DRAFT:
        raise HTTPException(status_code=400, detail="Can only modify team of DRAFT protocols")
    team = session.exec(
        select(ProtocolTeam).where(
            ProtocolTeam.protocol_id == protocol_id,
            ProtocolTeam.user_id == user_id,
        )
    ).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team member not found")
    session.delete(team)
    session.commit()
