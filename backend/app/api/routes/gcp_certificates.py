import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlmodel import select

from app.api.deps import ResearcherUser, SessionDep
from app.models import (
    UserGCPCertificate,
    UserGCPCertificatePublic,
    UserGCPCertificatesPublic,
)

router = APIRouter(prefix="/users/me/gcp-certificates", tags=["gcp-certificates"])

UPLOAD_ROOT = Path("uploads")


def resolve_safe(stored_path: str) -> Path:
    """Resolve path ปลอดภัย กัน path traversal (Note #31)"""
    full = (UPLOAD_ROOT / stored_path).resolve()
    root = UPLOAD_ROOT.resolve()
    if root not in full.parents and full != root:
        raise HTTPException(status_code=403, detail="Invalid path")
    return full


def normalize_surname3(name: str | None) -> str:
    """ดึงนามสกุลอังกฤษ 3 ตัวแรก (พิมพ์เล็ก a-z) → fallback 'xxx'"""
    if not name:
        return "xxx"
    cleaned = re.sub(r'[^a-z]', '', name.lower())
    return cleaned[:3] if cleaned else "xxx"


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
    """อัปโหลดใบรับรอง GCP (path format: gcp/{surname3}/{type}_{YYYYMMDD}.pdf)"""
    surname3 = normalize_surname3(current_user.last_name_en)
    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    
    upload_dir = UPLOAD_ROOT / "gcp" / surname3
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    ext = Path(file.filename).suffix.lower() if file.filename else ".pdf"
    stored_name = f"{certificate_type}_{today}{ext}"
    stored_path = upload_dir / stored_name
    
    content = file.file.read()
    with open(stored_path, "wb") as f:
        f.write(content)
    
    cert = UserGCPCertificate(
        user_id=current_user.id,
        certificate_type=certificate_type,
        stored_path=f"gcp/{surname3}/{stored_name}",
        original_filename=file.filename,
        issued_date=datetime.fromisoformat(issued_date).replace(tzinfo=timezone.utc) if issued_date else None,
        expiry_date=datetime.fromisoformat(expiry_date).replace(tzinfo=timezone.utc) if expiry_date else None,
    )
    session.add(cert)
    session.commit()
    session.refresh(cert)
    return cert


@router.get("/{certificate_id}/download")
def download_certificate(
    certificate_id: uuid.UUID,
    session: SessionDep,
    current_user: ResearcherUser,
):
    """ดาวน์โหลดไฟล์ใบรับรอง (ตรวจสิทธิ์ + กัน path traversal)"""
    cert = session.get(UserGCPCertificate, certificate_id)
    if not cert:
        raise HTTPException(status_code=404, detail="Certificate not found")
    if cert.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    path = resolve_safe(cert.stored_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found on disk")
    return FileResponse(path, filename=cert.original_filename or path.name)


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
