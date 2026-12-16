import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from sqlmodel import select

from app.api.deps import ResearcherUser, SessionDep
from app.models import (
    UserGCPCertificate,
    UserGCPCertificatePublic,
    UserGCPCertificatesPublic,
)

router = APIRouter(prefix="/users/me/gcp-certificates", tags=["gcp-certificates"])


@router.get("", response_model=UserGCPCertificatesPublic)
def get_my_certificates(
    session: SessionDep,
    current_user: ResearcherUser,
) -> UserGCPCertificatesPublic:
    """ดูใบรับรอง GCP ของตัวเอง"""
    certs = session.exec(
        select(UserGCPCertificate).where(UserGCPCertificate.user_id == current_user.id)
    ).all()
    return UserGCPCertificatesPublic(data=certs, count=len(certs))


@router.post("", response_model=UserGCPCertificatePublic, status_code=201)
def upload_certificate(
    certificate_type: str = Form(default="GCP"),
    issued_date: str | None = Form(default=None),
    expiry_date: str | None = Form(default=None),
    file: UploadFile = File(...),
    session: SessionDep = None,
    current_user: ResearcherUser = None,
) -> UserGCPCertificate:
    """อัปโหลดใบรับรอง GCP"""
    upload_dir = Path("uploads/gcp") / str(current_user.id)
    upload_dir.mkdir(parents=True, exist_ok=True)

    ext = Path(file.filename).suffix.lower() if file.filename else ".pdf"
    stored_name = f"{certificate_type}_{uuid.uuid4().hex[:8]}{ext}"
    stored_path = upload_dir / stored_name

    content = file.file.read()
    with open(stored_path, "wb") as f:
        f.write(content)

    cert = UserGCPCertificate(
        user_id=current_user.id,
        certificate_type=certificate_type,
        stored_path=str(stored_path.relative_to(Path("uploads"))),
        original_filename=file.filename,
        issued_date=datetime.fromisoformat(issued_date).replace(tzinfo=timezone.utc) if issued_date else None,
        expiry_date=datetime.fromisoformat(expiry_date).replace(tzinfo=timezone.utc) if expiry_date else None,
    )
    session.add(cert)
    session.commit()
    session.refresh(cert)
    return cert


@router.delete("/{certificate_id}", status_code=204)
def delete_certificate(
    certificate_id: uuid.UUID,
    session: SessionDep,
    current_user: ResearcherUser,
) -> None:
    """ลบใบรับรอง GCP"""
    cert = session.get(UserGCPCertificate, certificate_id)
    if not cert:
        raise HTTPException(status_code=404, detail="Certificate not found")
    if cert.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    session.delete(cert)
    session.commit()
