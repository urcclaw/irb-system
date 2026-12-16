import re
import uuid
from datetime import UTC, datetime
from enum import StrEnum

from pydantic import EmailStr, field_validator
from sqlmodel import Field, Relationship, SQLModel


def get_datetime_utc() -> datetime:
    return datetime.now(UTC)


LATIN_NAME = re.compile(r"^[A-Za-z][A-Za-z\s\-']*$")


def validate_latin_name(v: str | None) -> str | None:
    if v is None or v.strip() == "":
        return None
    v = v.strip()
    if not LATIN_NAME.fullmatch(v):
        raise ValueError("ใช้ได้เฉพาะตัวอักษรภาษาอังกฤษ A-Z, เว้นวรรค, -, '")
    return v


class UserRole(StrEnum):
    ADMIN = "ADMIN"
    SECRETARY = "SECRETARY"
    RESEARCHER = "RESEARCHER"
    REVIEWER = "REVIEWER"


class ProtocolStatus(StrEnum):
    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    SCREENING = "SCREENING"
    PENDING_ASSIGNMENT = "PENDING_ASSIGNMENT"
    UNDER_REVIEW = "UNDER_REVIEW"
    AWAITING_DECISION = "AWAITING_DECISION"
    REVISION_REQUIRED = "REVISION_REQUIRED"
    RESUBMITTED = "RESUBMITTED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    ACTIVE = "ACTIVE"


class DocumentType(StrEnum):
    FULL_PROTOCOL = "FULL_PROTOCOL"
    CONSENT_FORM = "CONSENT_FORM"
    QUESTIONNAIRE = "QUESTIONNAIRE"
    PI_CV = "PI_CV"
    OTHER = "OTHER"


class ReviewType(StrEnum):
    EXPEDITED = "EXPEDITED"
    FULL_BOARD = "FULL_BOARD"


class EvaluationDecision(StrEnum):
    APPROVE = "APPROVE"
    APPROVE_WITH_REVISION = "APPROVE_WITH_REVISION"
    REQUEST_CLARIFICATION = "REQUEST_CLARIFICATION"
    REJECT = "REJECT"


class FollowUpStatus(StrEnum):
    OPEN = "OPEN"
    RESOLVED = "RESOLVED"
    DUE_SOON = "DUE_SOON"
    EXPIRING_SOON = "EXPIRING_SOON"
    EXPIRED = "EXPIRED"
    ON_TRACK = "ON_TRACK"


class Message(SQLModel):
    message: str


class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(SQLModel):
    sub: str | None = None


class NewPassword(SQLModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)


class UpdatePassword(SQLModel):
    current_password: str = Field(min_length=8, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class UserBase(SQLModel):
    email: EmailStr = Field(unique=True, index=True, max_length=255)
    is_active: bool = True
    is_superuser: bool = False
    full_name: str | None = Field(default=None, max_length=255)
    role: UserRole = Field(default=UserRole.RESEARCHER)
    degree: str | None = Field(default=None, max_length=120)
    major_field: str | None = Field(default=None, max_length=255)
    institution: str | None = Field(default=None, max_length=255)
    organization: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=40)
    first_name_en: str | None = Field(default=None, max_length=60)
    last_name_en: str | None = Field(default=None, max_length=60)


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)


class UserRegister(SQLModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=255)


class UserUpdate(SQLModel):
    email: EmailStr | None = Field(default=None, max_length=255)
    is_active: bool | None = None
    is_superuser: bool | None = None
    full_name: str | None = Field(default=None, max_length=255)
    password: str | None = Field(default=None, min_length=8, max_length=128)
    role: UserRole | None = None
    degree: str | None = None
    major_field: str | None = None
    institution: str | None = None
    organization: str | None = None
    phone: str | None = None
    first_name_en: str | None = None
    last_name_en: str | None = None


class UserUpdateMe(SQLModel):
    full_name: str | None = Field(default=None, max_length=255)
    email: EmailStr | None = Field(default=None, max_length=255)
    degree: str | None = None
    major_field: str | None = None
    institution: str | None = None
    organization: str | None = None
    phone: str | None = None
    first_name_en: str | None = None
    last_name_en: str | None = None

    @field_validator("first_name_en", "last_name_en")
    @classmethod
    def only_latin(cls, v: str | None) -> str | None:
        return validate_latin_name(v)


class User(UserBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    hashed_password: str
    created_at: datetime | None = Field(default_factory=get_datetime_utc)
    protocols: list["Protocol"] = Relationship(back_populates="owner", cascade_delete=True)
    review_assignments: list["ReviewAssignment"] = Relationship(back_populates="reviewer", cascade_delete=True)
    meeting_attendances: list["MeetingAttendance"] = Relationship(back_populates="user", cascade_delete=True)
    team_memberships: list["ProtocolTeam"] = Relationship(back_populates="user", cascade_delete=True)
    gcp_certificates: list["UserGCPCertificate"] = Relationship(back_populates="user", cascade_delete=True)


class UserPublic(UserBase):
    id: uuid.UUID
    created_at: datetime | None = None


class UsersPublic(SQLModel):
    data: list[UserPublic]
    count: int


class ProtocolBase(SQLModel):
    title_th: str = Field(min_length=1, max_length=500)
    title_en: str | None = Field(default=None, max_length=500)
    status: ProtocolStatus = Field(default=ProtocolStatus.DRAFT)
    irb_number: str | None = Field(default=None, max_length=50, index=True)
    sponsor: str | None = Field(default=None, max_length=255)
    is_thesis: bool = False
    start_date: datetime | None = None
    end_date: datetime | None = None
    expiry_date: datetime | None = None
    next_follow_up_date: datetime | None = None
    follow_up_status: FollowUpStatus | None = None
    report_frequency_months: int | None = Field(default=12, ge=1, le=12)
    last_saved_at: datetime | None = None
    owner_id: uuid.UUID | None = Field(default=None, foreign_key="user.id")


class ProtocolCreate(ProtocolBase):
    pass


class ProtocolUpdate(SQLModel):
    title_th: str | None = Field(default=None, min_length=1, max_length=500)
    title_en: str | None = Field(default=None, max_length=500)
    status: ProtocolStatus | None = None
    sponsor: str | None = None
    is_thesis: bool | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None
    expiry_date: datetime | None = None
    next_follow_up_date: datetime | None = None
    follow_up_status: FollowUpStatus | None = None
    report_frequency_months: int | None = None


class Protocol(ProtocolBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)
    updated_at: datetime | None = Field(default_factory=get_datetime_utc)
    owner: User | None = Relationship(back_populates="protocols")
    submissions: list["ProtocolSubmission"] = Relationship(back_populates="protocol", cascade_delete=True)
    review_assignments: list["ReviewAssignment"] = Relationship(back_populates="protocol", cascade_delete=True)
    meeting_protocols: list["MeetingProtocol"] = Relationship(back_populates="protocol", cascade_delete=True)
    team_members: list["ProtocolTeam"] = Relationship(back_populates="protocol", cascade_delete=True)


class ProtocolPublic(ProtocolBase):
    id: uuid.UUID
    created_at: datetime | None = None
    updated_at: datetime | None = None


class ProtocolsPublic(SQLModel):
    data: list[ProtocolPublic]
    count: int


class ProtocolSubmissionBase(SQLModel):
    submission_no: int = Field(default=1, ge=1)
    cover_letter: str | None = Field(default=None)
    revision_source: str | None = Field(default=None, max_length=50)
    revision_note: str | None = Field(default=None)


class ProtocolSubmissionCreate(ProtocolSubmissionBase):
    protocol_id: uuid.UUID


class ProtocolSubmission(ProtocolSubmissionBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    submitted_at: datetime | None = Field(default_factory=get_datetime_utc)
    protocol_id: uuid.UUID = Field(foreign_key="protocol.id", nullable=False)
    protocol: Protocol | None = Relationship(back_populates="submissions")
    documents: list["Document"] = Relationship(back_populates="submission", cascade_delete=True)


class ProtocolSubmissionPublic(ProtocolSubmissionBase):
    id: uuid.UUID
    submitted_at: datetime | None = None
    protocol_id: uuid.UUID
    documents: list["DocumentPublic"] = []


class DocumentBase(SQLModel):
    document_type: str = Field(max_length=100)
    stored_path: str | None = Field(default=None, max_length=500)
    original_filename: str | None = Field(default=None, max_length=300)
    version: int = Field(default=1, ge=1)


class DocumentCreate(DocumentBase):
    submission_id: uuid.UUID


class Document(DocumentBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    uploaded_at: datetime | None = Field(default_factory=get_datetime_utc)
    submission_id: uuid.UUID = Field(foreign_key="protocolsubmission.id", nullable=False)
    submission: ProtocolSubmission | None = Relationship(back_populates="documents")


class DocumentPublic(DocumentBase):
    id: uuid.UUID
    uploaded_at: datetime | None = None
    submission_id: uuid.UUID


class ReviewAssignmentBase(SQLModel):
    reviewer_id: uuid.UUID = Field(foreign_key="user.id")
    protocol_id: uuid.UUID = Field(foreign_key="protocol.id")
    review_type: ReviewType = Field(default=ReviewType.EXPEDITED)
    status: str = Field(default="PENDING", max_length=50)
    assigned_at: datetime | None = Field(default_factory=get_datetime_utc)


class ReviewAssignment(ReviewAssignmentBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    reviewer: User | None = Relationship(back_populates="review_assignments")
    protocol: Protocol | None = Relationship(back_populates="review_assignments")
    comments: list["ReviewComment"] = Relationship(back_populates="assignment", cascade_delete=True)


class ReviewAssignmentPublic(ReviewAssignmentBase):
    id: uuid.UUID


class ReviewCommentBase(SQLModel):
    assignment_id: uuid.UUID = Field(foreign_key="reviewassignment.id")
    section: str | None = Field(default=None, max_length=100)
    comment_text: str | None = Field(default=None)
    is_confidential: bool = False


class ReviewComment(ReviewCommentBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)
    assignment: ReviewAssignment | None = Relationship(back_populates="comments")


class ReviewCommentPublic(ReviewCommentBase):
    id: uuid.UUID
    created_at: datetime | None = None


class MeetingBase(SQLModel):
    title: str = Field(min_length=1, max_length=255)
    scheduled_at: datetime
    ended_at: datetime | None = None
    room_id: uuid.UUID | None = Field(default=None, foreign_key="meetingroom.id")
    quorum_met: bool = False
    status: str = Field(default="SCHEDULED", max_length=50)


class MeetingCreate(MeetingBase):
    pass


class Meeting(MeetingBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)
    protocols: list["MeetingProtocol"] = Relationship(back_populates="meeting", cascade_delete=True)
    attendances: list["MeetingAttendance"] = Relationship(back_populates="meeting", cascade_delete=True)
    agendas: list["MeetingAgenda"] = Relationship(back_populates="meeting", cascade_delete=True)
    summaries: list["SecretarySummary"] = Relationship(back_populates="meeting", cascade_delete=True)


class MeetingPublic(MeetingBase):
    id: uuid.UUID
    created_at: datetime | None = None


class MeetingsPublic(SQLModel):
    data: list[MeetingPublic]
    count: int


class MeetingRoomBase(SQLModel):
    name: str = Field(min_length=1, max_length=100)
    capacity: int = Field(default=20, ge=1)
    location: str | None = Field(default=None, max_length=255)
    is_active: bool = True


class MeetingRoomCreate(MeetingRoomBase):
    pass


class MeetingRoomUpdate(SQLModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    capacity: int | None = Field(default=None, ge=1)
    location: str | None = None
    is_active: bool | None = None


class MeetingRoom(MeetingRoomBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)


class MeetingRoomPublic(MeetingRoomBase):
    id: uuid.UUID
    created_at: datetime | None = None


class MeetingRoomsPublic(SQLModel):
    data: list[MeetingRoomPublic]
    count: int


class MeetingProtocolBase(SQLModel):
    meeting_id: uuid.UUID = Field(foreign_key="meeting.id")
    protocol_id: uuid.UUID = Field(foreign_key="protocol.id")
    agenda_order: int = Field(default=1, ge=1)
    decision: str | None = Field(default=None, max_length=100)


class MeetingProtocol(MeetingProtocolBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    meeting: Meeting | None = Relationship(back_populates="protocols")
    protocol: Protocol | None = Relationship(back_populates="meeting_protocols")


class MeetingProtocolPublic(MeetingProtocolBase):
    id: uuid.UUID


class MeetingAttendanceBase(SQLModel):
    meeting_id: uuid.UUID = Field(foreign_key="meeting.id")
    user_id: uuid.UUID = Field(foreign_key="user.id")
    present: bool = False
    role_in_meeting: str | None = Field(default=None, max_length=100)


class MeetingAttendance(MeetingAttendanceBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    checked_in_at: datetime | None = None
    meeting: Meeting | None = Relationship(back_populates="attendances")
    user: User | None = Relationship(back_populates="meeting_attendances")


class MeetingAttendancePublic(MeetingAttendanceBase):
    id: uuid.UUID
    checked_in_at: datetime | None = None


class EvaluationBase(SQLModel):
    protocol_id: uuid.UUID = Field(foreign_key="protocol.id")
    reviewer_id: uuid.UUID = Field(foreign_key="user.id")
    eval_token: str | None = Field(default=None, max_length=100, index=True)
    token_expires_at: datetime | None = None
    decision: EvaluationDecision | None = None
    scores_json: str | None = Field(default=None)
    comments_json: str | None = Field(default=None)
    status: str = Field(default="DRAFT", max_length=50)


class Evaluation(EvaluationBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)
    updated_at: datetime | None = Field(default_factory=get_datetime_utc)


class EvaluationPublic(EvaluationBase):
    id: uuid.UUID
    created_at: datetime | None = None
    updated_at: datetime | None = None


class SecretarySummaryBase(SQLModel):
    protocol_id: uuid.UUID = Field(foreign_key="protocol.id")
    meeting_id: uuid.UUID = Field(foreign_key="meeting.id")
    summary_text: str | None = Field(default=None)
    decision: str | None = Field(default=None, max_length=100)
    conditions: str | None = Field(default=None)


class SecretarySummary(SecretarySummaryBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)
    meeting: Meeting | None = Relationship(back_populates="summaries")


class SecretarySummaryPublic(SecretarySummaryBase):
    id: uuid.UUID
    created_at: datetime | None = None


class MeetingAgendaBase(SQLModel):
    meeting_id: uuid.UUID = Field(foreign_key="meeting.id")
    protocol_id: uuid.UUID | None = Field(default=None, foreign_key="protocol.id")
    agenda_order: int = Field(default=1, ge=1)
    title: str = Field(min_length=1, max_length=255)
    notes: str | None = Field(default=None)


class MeetingAgenda(MeetingAgendaBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    meeting: Meeting | None = Relationship(back_populates="agendas")


class MeetingAgendaPublic(MeetingAgendaBase):
    id: uuid.UUID


class CorrespondenceBase(SQLModel):
    protocol_id: uuid.UUID | None = Field(default=None, foreign_key="protocol.id")
    letter_type: str = Field(max_length=100)
    running_number: str | None = Field(default=None, max_length=100)
    subject: str = Field(min_length=1, max_length=500)
    body: str | None = Field(default=None)
    issued_at: datetime | None = Field(default_factory=get_datetime_utc)


class Correspondence(CorrespondenceBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)


class CorrespondencePublic(CorrespondenceBase):
    id: uuid.UUID


class IrbNumberSequenceBase(SQLModel):
    year_be: int = Field(ge=2500, le=3000)
    prefix: str = Field(default="REC", max_length=20)
    sequence_counter: int = Field(default=0, ge=0)


class IrbNumberSequence(IrbNumberSequenceBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)


class AuditLogBase(SQLModel):
    user_id: uuid.UUID | None = Field(default=None, foreign_key="user.id")
    action: str = Field(max_length=100)
    entity_type: str | None = Field(default=None, max_length=100)
    entity_id: uuid.UUID | None = None
    details: str | None = Field(default=None)


class AuditLog(AuditLogBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime | None = Field(default_factory=get_datetime_utc)


class AuditLogPublic(AuditLogBase):
    id: uuid.UUID
    created_at: datetime | None = None


# === NEW: Phase 2B Models ===

class ProtocolTeamBase(SQLModel):
    protocol_id: uuid.UUID = Field(foreign_key="protocol.id")
    user_id: uuid.UUID = Field(foreign_key="user.id")
    role: str = Field(default="CO_INVESTIGATOR", max_length=50)


class ProtocolTeam(ProtocolTeamBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    added_at: datetime | None = Field(default_factory=get_datetime_utc)
    protocol: Protocol | None = Relationship(back_populates="team_members")
    user: User | None = Relationship(back_populates="team_memberships")


class ProtocolTeamPublic(ProtocolTeamBase):
    id: uuid.UUID
    added_at: datetime | None = None


class ProtocolTeamsPublic(SQLModel):
    data: list[ProtocolTeamPublic]
    count: int


class UserGCPCertificateBase(SQLModel):
    user_id: uuid.UUID = Field(foreign_key="user.id")
    certificate_type: str = Field(default="GCP", max_length=50)
    stored_path: str | None = Field(default=None, max_length=500)
    original_filename: str | None = Field(default=None, max_length=300)
    issued_date: datetime | None = None
    expiry_date: datetime | None = None


class UserGCPCertificate(UserGCPCertificateBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    uploaded_at: datetime | None = Field(default_factory=get_datetime_utc)
    user: User | None = Relationship(back_populates="gcp_certificates")


class UserGCPCertificatePublic(UserGCPCertificateBase):
    id: uuid.UUID
    uploaded_at: datetime | None = None


class UserGCPCertificatesPublic(SQLModel):
    data: list[UserGCPCertificatePublic]
    count: int