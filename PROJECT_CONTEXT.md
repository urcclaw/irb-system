
"**ช่วยสร้างไฟล์** `PROJECT_CONTEXT.md` **โดยมีเงื่อนไขดังนี้:**

- ส่งออกมาเป็น **Code Block เดียว** (Single Code Block) เท่านั้น
- หากมีตัวอย่างโค้ด (R/Python/JS/Bash) ให้ใช้ **การย่อหน้า 4 spaces** แทนการครอบด้วย **Backtick**

# PROJECT_CONTEXT.md: IRB System - Project Context & Handover Document

> Last Updated: 2026-12-04
> Current Phase: Phase 2B COMPLETE - Next: Phase 2B.1 (Upload Path + English Name Fields) then Phase 2C Reviewer Dashboard
> Branch: feature/part6-B-meeting-frontend
> Latest Commit: feat/phase2b-complete (merged with --no-ff)
> Migration Version: dd1789521dba (change document_type to varchar)

> GitHub: https://github.com/urcclaw/irb-system

---

# COMMANDS REFERENCE

## Terminal Setup (3-5 terminals)

| # | Purpose | Command | Notes |
|---|---------|---------|-------|
| 1 | DB | docker compose up -d db | Run once at startup |
| 2 | Backend | cd backend && uv run fastapi dev app/main.py | Keep running (auto-reload) |
| 3 | Frontend | cd frontend && bun run dev | Keep running (auto-reload) |
| 4 | Scripts | cd backend && python -m app.seed_users | For migrations, seeds, tests |
| 5 | Git | cd /home/dev/irb-system && git ... | For commits and pushes |

## Docker Commands

    # Force rebuild without cache
    docker compose build --no-cache backend

    # Start system after build
    docker compose up -d --build db backend

    # View logs
    docker compose logs -f backend

    # Nuclear reset (ALL DATA LOST!)
    docker compose down -v
    docker compose up -d db

    # Check status
    docker compose ps

## Backend Commands

    cd /home/dev/irb-system/backend

    # Run backend (dev mode)
    uv run fastapi dev app/main.py

    # Run backend with log แบบ real-time (สำคัญสำหรับ debug 500 errors)
    cd /home/dev/irb-system/backend
    pkill -f "fastapi dev"
    uv run fastapi dev app/main.py 2>&1 | tee /tmp/backend.log

    # ดู log ย้อนหลัง
    tail -50 /tmp/backend.log

    # Migrations
    alembic revision --autogenerate -m "description"
    alembic upgrade head
    alembic downgrade -1

    # Seed data
    python -m app.seed_users
    python -m app.seed_demo_data

    # Test imports
    python3 -c "from app.models import *; print('OK')"

    # Cleanup orphan protocols (DRAFT + ไม่มี irb_number) - เวอร์ชันเดิม (ลบเฉพาะ DB)
    python3 -c "
    from sqlmodel import Session, select
    from app.core.db import engine
    from app.models import Protocol, ProtocolStatus, ProtocolSubmission, Document
    with Session(engine) as session:
        orphans = session.exec(select(Protocol).where(
            Protocol.status == ProtocolStatus.DRAFT,
            Protocol.irb_number == None
        )).all()
        for p in orphans:
            for d in session.exec(select(Document).where(Document.protocol_id == p.id)).all():
                session.delete(d)
            for s in session.exec(select(ProtocolSubmission).where(ProtocolSubmission.protocol_id == p.id)).all():
                session.delete(s)
            session.delete(p)
        session.commit()
        print(f'ลบ orphan {len(orphans)} รายการ')
    "

    # Cleanup orphan protocols - เวอร์ชันใหม่ (PLANNED: ลบไฟล์บนดิสก์ด้วย)
    # ใช้ได้หลังเพิ่ม document.stored_path (Phase 2B.1)
    python3 -c "
    import shutil
    from pathlib import Path
    from sqlmodel import Session, select
    from app.core.db import engine
    from app.core.storage import UPLOAD_ROOT, resolve_safe
    from app.models import Protocol, ProtocolStatus, ProtocolSubmission, Document
    with Session(engine) as session:
        orphans = session.exec(select(Protocol).where(
            Protocol.status == ProtocolStatus.DRAFT,
            Protocol.irb_number == None
        )).all()
        folders = set()
        for p in orphans:
            for d in session.exec(select(Document).where(Document.protocol_id == p.id)).all():
                if d.stored_path:
                    folders.add(resolve_safe(d.stored_path).parent)
                session.delete(d)
            for s in session.exec(select(ProtocolSubmission).where(ProtocolSubmission.protocol_id == p.id)).all():
                session.delete(s)
            session.delete(p)
        session.commit()
        for f in folders:
            shutil.rmtree(f, ignore_errors=True)
        print(f'ลบ orphan {len(orphans)} รายการ, ลบโฟลเดอร์ {len(folders)} โฟลเดอร์')
    "

    # ลบโฟลเดอร์ว่างใน uploads (เช่น REC_003-006 ที่ค้างอยู่)
    find uploads -type d -empty -not -path "uploads" -not -regex "uploads/[0-9]+" -delete

    # List IRB numbers ที่ใช้แล้ว (ตรวจ duplicate)
    python3 -c "
    from sqlmodel import Session, select
    from app.core.db import engine
    from app.models import Protocol
    with Session(engine) as session:
        for n in session.exec(select(Protocol.irb_number).where(Protocol.irb_number != None)).all():
            print(n)
    "

## Frontend Commands

    cd /home/dev/irb-system/frontend

    # Run frontend (dev mode)
    bun run dev

    # Run frontend with clean (สำคัญเมื่อแก้ vite.config หรือเพิ่ม route file ใหม่)
    cd /home/dev/irb-system/frontend
    pkill -f "vite"
    rm -rf node_modules/.vite
    bun run dev

    # Generate API client from openapi.json
    bun run generate-client

    # Production build
    bun run build

## Git Commands (Y-Shaped Workflow)

    cd /home/dev/irb-system

    # Update PROJECT_CONTEXT.md regularly!
    git add PROJECT_CONTEXT.md
    git commit -m "docs: update project context"

    # Create feat branch BEFORE committing
    git checkout -b feat/description

    # Commit
    git add -A
    git commit -m "feat: description"

    # Push feat branch
    git push origin feat/description

    # Merge with --no-ff (creates Y shape)
    git checkout feature/part6-B-meeting-frontend
    git merge feat/description --no-ff -m "Merge feat: description"
    git push origin feature/part6-B-meeting-frontend

    # Delete feat branch
    git branch -d feat/description
    git push origin --delete feat/description

    # Verify Y-shape graph
    git log --oneline --graph -8

## Alembic Troubleshooting

    # Nuclear reset for repeated failures
    cd /home/dev/irb-system
    docker compose down -v
    docker compose up -d db
    sleep 5
    cd backend
    alembic upgrade head

    # Enum conflicts: use sa.String() in migration, keep StrEnum in models.py

---

# DEVELOPMENT STYLE GUIDE (FastAPI + React Template)

อ้างอิงสไตล์: https://github.com/fastapi/full-stack-fastapi-template

## Backend (FastAPI + SQLModel)
1. Project Structure: แยกส่วน api/routes/, core/, models.py, crud.py อย่างชัดเจน
2. Dependency Injection: ใช้ SessionDep และ CurrentUser จาก app.api.deps เสมอ
3. Response Model: ทุก Endpoint ต้องกำหนด response_model เสมอ
4. Type Hints: ใช้ Type Hints อย่างเคร่งครัด (Python 3.14+)
5. Error Handling: ใช้ HTTPException พร้อม status_code และ detail ที่ชัดเจน
6. Transaction Safety: Wrap multi-step writes ด้วย try/except + rollback เพื่อป้องกัน orphan records (รวมถึงลบไฟล์บนดิสก์ที่เขียนไปแล้วด้วย)
7. FK Order: สร้าง parent ก่อน child เสมอ (Protocol → Submission → Documents)
8. Validation: ตรวจซ้ำที่ backend ด้วย Pydantic field_validator เสมอ ห้ามเชื่อ frontend อย่างเดียว
9. File Path: เรียกผ่าน app/core/storage.py เท่านั้น ห้ามต่อ path เองใน route

## Frontend (React + TanStack Router)
1. File-Based Routing: route.tsx (Layout + Guard), index.tsx (Default Child), $id.tsx (Dynamic Route)
2. API Client: ใช้ Client จาก openapi-ts (v0.97+)
    - { body: {...} } สำหรับ POST/PATCH
    - { path: { id } } สำหรับ URL Params
    - { query: { skip, limit } } สำหรับ Query Params
3. Data Fetching: ใช้ useQuery, useSuspenseQuery และ useMutation จาก @tanstack/react-query
4. Response Handling (Axios 3-Layer):

    const items = Array.isArray(data?.data?.data) ? data.data.data : []

5. UI Components: ใช้ shadcn/ui (Radix UI) และ Tailwind CSS
6. Auth Guard: ใช้ useEffect ใน Layout Component (ไม่ใช้ beforeLoad)
7. Theme-Aware Styling: ใช้ CSS variables (bg-background, text-foreground, bg-card, bg-muted) แทน hardcoded colors
8. Dynamic Routes: ใช้ Link to="/path/$paramId" params={{ paramId: id }} ไม่ใช่ string interpolation
9. File Upload: ใช้ FormData + fetch() โดยตรง (ไม่ต้อง serialize ผ่าน openapi client)
10. Response Body: อ่าน response.text() ครั้งเดียวแล้ว parse JSON เอง (ห้ามเรียก .json() แล้ว .text() ซ้ำ)
11. Status Colors: สี badge สถานะต้องมีคู่ dark: เสมอ เช่น

    <Badge className="bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300">
      APPROVED
    </Badge>

## Git & Workflow
1. Y-Shaped Workflow: สร้าง Branch feat/... ทุกครั้ง, Merge ด้วย --no-ff
2. Commit Message: ใช้ Conventional Commits (feat:, fix:, docs:)
3. Update PROJECT_CONTEXT.md: อัปเดตทุกครั้งที่มีการเปลี่ยนแปลงสำคัญ

## AI Coding Rules (สำหรับทุกแชตใหม่)
- ทำตามสไตล์ fastapi/full-stack-fastapi-template
- Backend: SessionDep/CurrentUser, response_model ทุก endpoint, HTTPException, ตรวจ input ซ้ำด้วย Pydantic
- Frontend: useSuspenseQuery + Suspense, shadcn/ui, theme-aware classes เท่านั้น
- ห้าม hardcode สี (bg-white, text-gray-*) โดยไม่มีคู่ dark:
- ทุกไฟล์ที่ AI ส่งให้ต้องมี path เต็ม และส่งทั้งไฟล์ (ไม่ใช่เฉพาะส่วนที่แก้)
- ก่อนเขียนโค้ด ให้ขอดูไฟล์ปัจจุบันที่เกี่ยวข้องก่อนเสมอ
- ห้ามต่อ path ไฟล์เอง ใช้ฟังก์ชันใน app/core/storage.py
- Migration: ใช้ sa.String() สำหรับ enum และตรวจ autogenerate ก่อน apply ทุกครั้ง (Note #8, #26)

---

# CREDENTIALS

All passwords: password123

| Role | Emails |
|------|--------|
| Admin | admin@example.com |
| Secretary | secretary@example.com |
| Researchers | researcher1@example.com through researcher6@example.com |
| Reviewers | reviewer1@example.com through reviewer5@example.com |

Researchers (พร้อม last_name_en ที่ต้องเพิ่มใน seed_users.py - PLANNED):

| # | ชื่อ | แผนก | first_name_en | last_name_en |
|---|------|------|---------------|--------------|
| 1 | นางสาวศรีรัตน์ แก้วกัลยา | งานการพยาบาลผู้ป่วยวิสัญญี | Sriratana | Kaewkalaya |
| 2 | ดร.สมชาย ใจดี | ภาควิชาอายุรศาสตร์ | Somchai | Jaidee |
| 3 | รศ.ดร.วิชัย วิชาการ | ภาควิชาศัลยศาสตร์ | Wichai | Wichakan |
| 4 | ผศ.ดร.สมหญิง ผู้ตรวจสอบ | ภาควิชาพยาธิวิทยา | Somying | Phutrucsob |
| 5 | นพ.ทยา รักวิจัย | ภาควิชาเวชศาสตร์ชุมชน | Thaya | Rakwijai |
| 6 | ดร.มานี มีสุข | ภาควิชาเภสัชวิทยา | Manee | Meesuk |

(ค่า EN เป็นข้อมูลทดสอบสมมติ)

Reviewers:
1. ศ.ดร.ประเสริฐ เจริญธรรม (ภาควิชาอายุรศาสตร์)
2. รศ.ดร.วิภา ดีพร้อม (ภาควิชาศัลยศาสตร์)
3. ผศ.ดร.สมศักดิ์ มั่นคง (ภาควิชาพยาธิวิทยา)
4. ดร.อรุณ สว่างจิต (ภาควิชาเวชศาสตร์ชุมชน)
5. นพ.ชัยวัฒน์ ปลอดภัย (ภาควิชาเภสัชวิทยา)

---

# PROJECT STATUS

## COMPLETED

### Phase 1: Foundation
- FastAPI + SQLModel + PostgreSQL backend
- JWT auth with roles: ADMIN, SECRETARY, RESEARCHER, REVIEWER
- Protocol CRUD with status workflow
- Document upload system
- Review assignment system
- Frontend: Dashboard, Protocols list/detail, Login

### Phase 2: Meeting System Backend
- Meeting model + 13 API endpoints
- MeetingProtocol junction table
- MeetingAttendance model
- Migration + seed data

### Phase 3: Meeting System Frontend
- Meeting dashboard with calendar picker
- MeetingCreateDialog with room dropdown
- Meeting detail page + review assignment dialog
- Attendance check-in
- Meeting Rooms Admin Page (/admin/meeting-rooms) - Full CRUD
- TanStack Router split: admin.tsx to route.tsx + index.tsx
- Meetings table: added time+room, removed quorum, added edit/delete
- Edit/Delete dialogs + room dropdown in Edit Meeting Dialog

### Phase 2A: Backend Models (COMPLETED 2026-12-02)
- Added 5 new models: Evaluation, SecretarySummary, MeetingAgenda, Correspondence, IrbNumberSequence
- Added 8 new enums (as StrEnum in models.py, stored as String in DB)
- Added follow-up tracking fields to Protocol
- Migration c46d9e1ced2e successful (using String columns for enum fields)
- Database reset + seeded 13 users + 5 meeting rooms

### Phase 2A: API Endpoints (COMPLETED 2026-12-02)
- Added 3 evaluation endpoints (POST create, GET read, POST upload PDF)
- Added 5 secretary endpoints (summary CRUD, dashboard, pre-meeting, follow-up)
- Fixed deps.py Python 3 syntax and double prefix issue
- All endpoints tested and working

### Phase 2A: Frontend Secretary Dashboard & Protocols (COMPLETED 2026-12-02)
- Created secretary/route.tsx, secretary/index.tsx
- Created PreMeetingTasks.tsx, FollowUpTasks.tsx, DashboardStatistics.tsx
- Created secretary/protocols.tsx and secretary/protocols.$id.tsx
- Created EvaluationStatus.tsx and SummaryEditor.tsx
- Implemented Role-Based Sidebar
- Seeded demo data

### Phase 2B: Researcher Dashboard (COMPLETED 2026-12-02)
- Updated ProtocolPublic to include expiry_date and next_follow_up_date
- Created researcher/route.tsx (Layout + Auth Guard)
- Created researcher/index.tsx (Dashboard with Statistics, Upcoming Meetings, Expiring Protocols)
- Created ResearcherStatistics.tsx, UpcomingMeetings.tsx, ExpiringProtocols.tsx
- Updated Sidebar to point "My Protocols" to /researcher
- Seeded demo data with meeting and expiring protocol

### User Profile Settings (COMPLETED 2026-12-03)
- Created /settings page for researchers
- Added Dropdowns with "Other" logic for: Degree, Major Field, Institution, Department, Organization
- Grouped education fields in dedicated Card with GraduationCap icon
- State management for _other fields when "Other" is selected
- Auto-save to User profile via updateUserProfile hook in useAuth.tsx
- Added fields to User model: degree, major_field, institution, organization, phone
- Migration 800e443d8029 created and applied successfully

### Dark Mode Support (COMPLETED 2026-12-03)
- Created useTheme.tsx hook with ThemeProvider (light/dark/system)
- Added ThemeProvider to main.tsx wrapping the entire app
- Updated index.css with CSS variables for both :root and .dark themes
- Updated tailwind.config.js with darkMode: ["class"]
- Updated dropdown-menu.tsx to use CSS variables (bg-popover, text-popover-foreground)
- Updated AppSidebar.tsx with Appearance menu (Light/Dark/System)
- Updated all Layout routes (researcher/route.tsx, secretary/route.tsx) to use bg-background instead of bg-gray-50
- Updated researcher/index.tsx to use useSuspenseQuery pattern and theme-aware classes
- Updated ResearcherStatistics.tsx, UpcomingMeetings.tsx, ExpiringProtocols.tsx for dark mode
- Updated submit.tsx with theme-aware classes

### useAuth Hook Enhancement (COMPLETED 2026-12-03)
- Added updateUserMutation using UsersService.updateUserMe
- Added updateUserProfile helper function
- Auto-invalidates currentUser query after update
- Integrated showSuccessToast from useCustomToast

### Researcher Multi-step Form UI (COMPLETED 2026-12-03)
- Created submit.tsx with 6-step form (Protocol, Investigator, Methods, Subjects, DSMB, Documents)
- Added auto-fill from user profile (degree, major_field, institution, department, email, phone)
- Added Dropdown + "Other" input for Degree, Major Field, Institution in Step 2
- Grouped education fields in Card component
- Added Date Picker for start/end dates using shadcn Calendar
- Added file upload with preview for Step 6
- Progress bar with step indicators

### Researcher Submission API Integration (COMPLETED 2026-12-03)
- Added POST /api/v1/protocols/submit endpoint (multipart/form-data + file upload)
- Handles 6-step form data + 4 required files + optional other_files
- Stores extra form fields in submission.cover_letter as JSON (not in Protocol model)
- Creates Protocol → Submission → Documents in correct FK order
- Auto-generates IRB number on submission (status: DRAFT → SUBMITTED)
- Added GET /api/v1/protocols/{id}/detail endpoint (returns protocol + submission + documents + form_data JSON)
- Created protocols.$protocolId.tsx (detail page with useSuspenseQuery)
- Added Vite proxy /api → localhost:8000 (fixes CORS + 404 on frontend fetch)
- Added form validation per step (manual, not Zod)
- Added orphan protocol cleanup on error (try/except + rollback)
- Migration dd1789521dba: changed document.document_type from enum to VARCHAR (fixes InvalidTextRepresentation)

Git Status:
- Branch feature/part6-B-meeting-frontend pushed to remote
- Y-shaped workflow maintained
- Latest merge: feat/phase2b-complete (Phase 2B full workflow)
- Migrations applied: c46d9e1ced2e → 800e443d8029 → dd1789521dba

## IN PROGRESS

(ไม่มี - Phase 2B เสร็จสมบูรณ์แล้ว)

## NEXT STEPS

### Phase 2B.1: Upload Path Refactor + English Name Fields (PLANNED - ทำก่อน Phase 2C, ~0.5-1 day)

เหตุผล: โครงสร้างโฟลเดอร์เดิม (REC_007_69_นางสาวศรีรัตน์_แก้วกัลยา/01-protocol/) มีภาษาไทยและชื่อบุคคลใน path (ปัญหา encoding + PDPA) และ path ถูกเก็บถาวร จึงควรแก้ก่อนมีข้อมูลจริง

Checklist:
1. backend/app/core/storage.py - NEW (path helpers, ดูหัวข้อ Document Upload Structure)
2. models.py - เพิ่ม first_name_en, last_name_en ใน User, UserUpdateMe, UserPublic (nullable, max_length=60) + field_validator (Latin only)
3. models.py - เพิ่ม Document.stored_path (relative จาก uploads/) และ Document.original_filename
4. Migration ใหม่ - ใช้ sa.String(), nullable=True, ตรวจ autogenerate ตาม Note #26 ก่อน apply
5. seed_users.py - ใส่ first_name_en/last_name_en ให้ researcher 6 คน (ตารางใน CREDENTIALS)
6. settings.tsx - เพิ่มช่อง "ชื่อ (อังกฤษ)" และ "นามสกุล (อังกฤษ)" ในการ์ดข้อมูลส่วนตัว + validate A-Z, เว้นวรรค, -, '
7. submit.tsx Step 2 - เพิ่ม pi_last_name_en (auto-fill จากโปรไฟล์ แก้ได้) + บังคับกรอก
8. submit.tsx - ถ้าโปรไฟล์ยังไม่มี last_name_en ให้แสดงข้อความพร้อมลิงก์ไป /settings
9. POST /protocols/submit - รับ pi_last_name_en ส่งเข้า build_submission_dir(), เก็บ stored_path + original_filename, เก็บ pi_last_name_en ใน cover_letter JSON
10. Rollback ใน /submit - ถ้า error ให้ลบโฟลเดอร์บนดิสก์ที่เพิ่งสร้างด้วย (shutil.rmtree)
11. อัปเดต cleanup script (ใช้เวอร์ชันใหม่ใน Backend Commands)
12. Download endpoint - GET /api/v1/documents/{id}/download ตรวจสิทธิ์ + resolve_safe()
13. ลบโฟลเดอร์ทดสอบเดิม uploads/2569/REC_001-007 แล้ว seed ใหม่ (ไม่ต้อง migrate)
14. bun run generate-client
15. อัปเดต PROJECT_CONTEXT.md

Decisions ที่ตกลงแล้ว:
- ใช้ทางเลือก B: ให้ผู้ใช้กรอก last_name_en เอง (ไม่ใช้ transliteration อัตโนมัติ)
- บังคับกรอกก่อนยื่นโครงการ (ไม่ใช้ fallback xxx ในการใช้งานจริง; xxx ใช้เป็นด่านสุดท้ายใน storage.py เท่านั้น)
- ใช้นามสกุลของ PI ในฟอร์ม Step 2 (ไม่ใช่ current user) เพราะโฟลเดอร์สื่อถึงเจ้าของโครงการ
- ยังไม่แยก title_prefix / first_name_th / last_name_th (เลื่อนไปทำตอน Certificate/Correspondence Phase 3-4)

### Phase 2C: Reviewer Dashboard (1-2 days)
- My Assignments list (filter by reviewer_id)
- Evaluation form (A/B/C/D - 44 items, JSON storage)
- Public evaluation page (via token link, no login required)
- Token-based access (30-day expiry, draft auto-save)
- File: frontend/src/routes/_layout/reviewer/route.tsx + index.tsx
- File: frontend/src/routes/reviewer/evaluations.$evalToken.tsx (public, no auth)
- Backend: extend evaluations.py with token-based GET/POST
- Note: Reviewer จะเห็นโครงการเฉพาะเมื่อ status = UNDER_REVIEW (หลังเลขาผ่านระยะที่ 1: Secretary Screening)

### Phase 2D: Admin Dashboard (1 day)
- User management
- System settings (IRB number format, email SMTP)
- Audit logs

### Phase 3: Email + Certificate (1-2 days)
- Gmail SMTP integration (free, 500 emails/day)
- Certificate PDF generation (dynamic template, QR code)
- Email notifications (submit, assign, decision)
- เพิ่ม title_prefix, first_name_th, last_name_th ใน User (ถ้าจำเป็นต่อรูปแบบใบรับรอง)

### Phase 4: PDF Generation (1-2 days)
- Meeting minutes PDF
- Approval certificate PDF
- Correspondence letters (with running number สธ. 0315.2 (40.1)/...)

### Phase 5: Testing + Deploy (2-3 days)
- Unit tests + E2E tests
- Docker + CI/CD
- Production deployment

---

# DATABASE SCHEMA

## Existing Tables (12 tables)
- user - Users with roles (UPDATED: added degree, major_field, institution, organization, phone; PLANNED: first_name_en, last_name_en)
- protocol - Research protocols with status workflow + follow-up tracking fields
- protocolsubmission - Submission versions (cover_letter stores form JSON)
- document - Uploaded documents (PDF) [document_type is VARCHAR, not enum; PLANNED: stored_path, original_filename]
- reviewassignment - Reviewer assignments
- reviewcomment - Reviewer comments
- meeting - Meetings
- meetingprotocol - Meeting-Protocol junction
- meetingattendance - Attendance records
- meetingroom - Meeting rooms (5 seeded)
- item - Todo items
- auditlog - Audit trail

## New Tables Added (Phase 2A - 5 tables)
- evaluation - Reviewer evaluations (A/B/C/D sections as JSON, token-based access)
- secretarysummary - Secretary consolidated letter to researcher
- meetingagenda - Meeting agenda items (supports non-protocol agenda items)
- correspondence - Official correspondence letters (with running number)
- irbnumbersequence - IRB number running number tracker (resets yearly)

## Planned Column Changes (Phase 2B.1)

| Table | Column | Type | Notes |
|-------|--------|------|-------|
| user | first_name_en | VARCHAR(60) NULL | Latin only |
| user | last_name_en | VARCHAR(60) NULL | Latin only, ใช้สร้าง surname3 |
| document | stored_path | VARCHAR NULL | relative จาก uploads/ เช่น 2569/REC_007_69_kae/S01_submit/FULL_PROTOCOL_v1_a1b2c3d4.pdf |
| document | original_filename | VARCHAR NULL | ชื่อไฟล์ต้นฉบับที่ผู้ใช้อัปโหลด (แสดงใน UI) |
| protocolsubmission | revision_source | VARCHAR NULL | SCREENING / MEETING (ดู Open Items) |
| protocolsubmission | revision_note | TEXT NULL | หมายเหตุจากเลขา |

## Key Design Decisions
- Enum fields stored as String (not PostgreSQL ENUM type) to avoid migration conflicts
- Python StrEnum used for type safety at application layer
- followupstatus enum kept from original (OPEN, RESOLVED) + added new values (DUE_SOON, EXPIRING_SOON, EXPIRED, ON_TRACK)
- secretarysummary.meeting_id is NOT NULL (required field)
- evaluation.eval_token for anonymous reviewer access (30-day expiry)
- User profile flexible text fields for "Other" selections in dropdowns
- Theme uses CSS variables (bg-background, text-foreground, bg-card, bg-muted) for automatic dark mode
- Form fields ที่ไม่มีใน Protocol model ถูกเก็บใน submission.cover_letter (JSON) แทนการเพิ่ม column
- IRB number generated by sync max(seq) from protocol table + retry loop (prevents duplicates)
- Upload path เก็บจริงใน document.stored_path (relative) แล้วใช้ค่านั้นดาวน์โหลดเสมอ ห้ามคำนวณใหม่ (กันปัญหาเมื่อผู้ใช้แก้นามสกุลภายหลัง)
- ชื่อโฟลเดอร์ใช้อักษรอังกฤษล้วน ไม่มีชื่อเต็มบุคคล (กัน encoding + PDPA)

---

# CRITICAL TECHNICAL NOTES (Gotchas & Lessons Learned)

## 1. openapi-ts v0.97 API Signature
- OLD (v0.6x): { data: {...} } - DOES NOT WORK
- NEW (v0.97): { body: {...} } for POST/PATCH, { path: { id } } for URL params, { query: { skip, limit } } for query

## 2. Axios 3-Layer Response
- API returns: { data: [...], count: N }
- Axios wraps: response.data = envelope
- Access: const items = Array.isArray(data?.data?.data) ? data.data.data : []

## 3. SQLModel .count() does not exist
- WRONG: session.exec(select(func.count())).count()
- CORRECT: all_items = session.exec(select(Model)).all(); count = len(all_items)

## 4. TanStack Router File Structure
- route.tsx = Parent layout + auth guard (has Outlet)
- index.tsx = Default child (path: /_layout/admin/)
- other.tsx = Child route (path: /_layout/admin/other)
- Dynamic param: protocols.$protocolId.tsx → path /_layout/researcher/protocols/$protocolId

## 5. Git Y-Shaped Workflow
- Create feat branch BEFORE committing: git checkout -b feat/feature-name
- Merge back with --no-ff: git merge feat/feature-name --no-ff
- Delete branch after merge: git branch -d feat/feature-name
- Push both feat branch and feature branch

## 6. Database Cleanup Order (FK Dependencies)
1. ReviewComment
2. ReviewAssignment, Document, Certificate, FollowUpReport, SecretarySummary, MeetingProtocol, MeetingAttendance
3. ProtocolSubmission
4. Protocol, Meeting, AuditLog, Item
5. User

## 7. MeetingRoom API Method Names
- roomsReadMeetingRooms() NOT readMeetingRooms
- roomsCreateMeetingRoom() NOT createMeetingRoom
- roomsUpdateMeetingRoom() NOT updateMeetingRoom
- roomsDeleteMeetingRoom() NOT deleteMeetingRoom

## 8. PostgreSQL Enum Types - CRITICAL LESSON
- Problem: SQLAlchemy sa.Enum() tries to CREATE TYPE automatically, causing DuplicateObject errors
- Problem: create_type=False parameter doesn't work reliably in all SQLAlchemy versions
- Solution: Use sa.String() in migration files for enum columns, keep Python StrEnum in models.py
- Why: Application layer validates enum values, DB just stores strings
- Impact: Avoids all PostgreSQL enum type conflicts during migration
- Applied in migration 800e443d8029 (replaced sa.Enum with sa.String via regex)

## 9. Alembic Migration Best Practices
- Always DROP TABLE IF EXISTS CASCADE before CREATE TABLE in migration
- DROP TYPE IF EXISTS CASCADE before CREATE TYPE (if using enum types)
- When DB state is corrupted: docker compose down -v + docker compose up -d db (nuclear reset)
- After reset: alembic upgrade head runs all migrations from scratch
- Never manually INSERT into alembic_version table (causes migration chain breaks)

## 10. Model Relationships - Common Pitfalls
- When adding relationship to existing model (e.g., Protocol), ensure it's in the correct class
- Protocol class (table=True) vs ProtocolPublic class (no table) - easy to confuse
- back_populates must match exactly on both sides
- cascade_delete=True automatically deletes child records when parent is deleted

## 11. seed_users.py - FK Dependency Order
- Must delete in strict FK dependency order to avoid violations
- Script handles: ReviewComment to ReviewAssignment/Document/etc to ProtocolSubmission to Protocol/Meeting/etc to User
- MeetingRooms preserved (master data, no FK to User)

## 12. FastAPI Router Prefix - Must Not Duplicate
- If main.py has prefix="/users", then users.py must NOT have prefix="/users".
- If route file has prefix="/secretary", then main.py must NOT have prefix="/secretary".
- Solution: Choose one place to define prefix. Recommended: define in route file, and omit in main.py.

## 13. Vite Port Conflict & Cache
- If Vite says "Port 5173 is in use, trying another one...", it will run on 5174.
- Browser at localhost:5173 will still use stale code.
- Solution: Kill process with pkill -f "vite" or fuser -k 5173/tcp, then restart.
- Always clear cache: rm -rf node_modules/.vite before bun run dev.

## 14. Auth Guard in TanStack Router (useEffect vs beforeLoad)
- beforeLoad runs outside React component, so useAuth() (Context) cannot be called there.
- Solution: Use useEffect inside the layout component to check auth and redirect using useNavigate.
- This ensures the user state is fully loaded before redirecting.

## 15. Seed Data Script Location
- Script must be inside backend/app/ folder to be run as module (python -m app.seed_demo_data).
- If placed at backend root, use python seed_demo_data.py instead.

## 16. Expiring Protocols Date Filter
- To display expiring protocols on Frontend, ensure expiry_date is included in ProtocolPublic response model.
- Filtering logic: daysLeft = (expiry_date - today).days, display if 0 < daysLeft <= 90.

## 17. User Profile "Other" Logic
- Frontend: If dropdown value == 'Other', show text input bound to field_other.
- Submit: Send field = (value == 'Other' ? field_other : value).
- Backend: Save final string to DB column. No separate column needed for "Other" flag.

## 18. Theme-Aware Styling (Dark Mode)
- Use CSS variables instead of hardcoded colors:
    bg-white -> bg-card
    bg-gray-50 -> bg-background (at layout level) or bg-muted/50
    text-gray-900 -> text-foreground
    text-gray-500 -> text-muted-foreground
    border-gray-200 -> border
- This ensures automatic theme switching without writing dark: classes everywhere.
- Theme controlled by useTheme hook (light/dark/system) stored in localStorage.
- ThemeProvider must wrap the entire app in main.tsx.
- สีสถานะ (เขียว/เหลือง/แดง) ที่จำเป็นต้องใช้สีตรง ๆ ต้องมีคู่ dark: เสมอ (ดู Development Style Guide ข้อ 11)

## 19. useSuspenseQuery Pattern (Recommended)
- Separate query options into function: getProtocolsQueryOptions()
- Use useSuspenseQuery instead of useQuery to avoid isLoading/isError checks
- Wrap content with <Suspense fallback={...}>
- Matches Full Stack FastAPI Template pattern

## 20. Vite Proxy for API Requests (CRITICAL)
- Problem: Frontend fetch('/api/v1/...') goes to localhost:5173 (Vite) → 404 HTML page
- Symptom: "Unexpected end of JSON input" หรือ "Failed to execute 'json' on 'Response'"
- Solution: Add proxy in vite.config.ts:

    server: {
      port: 5173,
      proxy: {
        '/api': {
          target: 'http://localhost:8000',
          changeOrigin: true,
          secure: false,
        },
      },
    }

- After editing vite.config.ts: MUST restart Vite (rm -rf node_modules/.vite && bun run dev)
- Do NOT hardcode http://localhost:8000 in frontend fetch (breaks production + CORS)

## 21. Response Body Stream (Frontend Error Handling)
- WRONG: response.json() then response.text() in catch → "body stream already read"
- CORRECT: read text once, then parse manually:

    const rawText = await response.text()
    let parsed = null
    try { parsed = JSON.parse(rawText) } catch { /* not JSON */ }
    if (!response.ok) { throw new Error(parsed?.detail || rawText.slice(0,300)) }
    return parsed

- This handles both JSON errors and HTML error pages gracefully

## 22. Field Mapping: Form Fields Not in Model
- Problem: Form ส่ง field ที่ไม่มีใน Protocol model (title_en, sponsor, pi_name, sample_size, etc.)
- WRONG: Protocol(**all_form_fields) → TypeError / 500
- CORRECT: Map field จริงของ model แล้วเก็บส่วนเกินใน JSON:

    protocol = Protocol(title=title_th, abstract=abstract, ...)  # only model fields
    submission = ProtocolSubmission(cover_letter=json.dumps(form_snapshot), ...)

- Detail endpoint parses cover_letter JSON → form_data for frontend display

## 23. FK Constraint Order (Submission before Documents)
- Problem: Document.submission_id is NOT NULL → สร้าง Document ก่อน Submission = IntegrityError
- WRONG ORDER: Protocol → Documents → Submission
- CORRECT ORDER: Protocol → Submission → Documents
- Reason: Document.submission_id ต้อง reference existing submission.id

## 24. IRB Number Duplicate Prevention (CRITICAL)
- Problem: InstitutionSetting.sequence_counter ไม่ sync กับข้อมูลจริงใน protocol table
- Symptom: "duplicate key value violates unique constraint ix_protocol_irb_number"
- Root cause: Seed data สร้าง protocol ด้วย irb_number ตรงๆ โดยไม่ผ่าน counter
- Solution: generate_irb_number() ต้อง:
    1. Query MAX(seq) จาก protocol table ด้วย LIKE pattern 'REC %/69'
    2. ถ้า counter < max_seq → sync counter = max_seq
    3. Retry loop: increment → check duplicate → ถ้าซ้ำให้ retry (max 100 ครั้ง)
- Code pattern:

    existing_numbers = session.exec(select(Protocol.irb_number).where(
        Protocol.irb_number.like(f"{prefix} %/{year_short}")
    )).all()
    max_seq = max(int(n.split()[-1].split('/')[0]) for n in existing_numbers if n) or 0
    if inst.sequence_counter < max_seq: inst.sequence_counter = max_seq
    for _ in range(100):
        inst.sequence_counter += 1
        irb = format(...)
        if not session.exec(select(Protocol).where(Protocol.irb_number == irb)).first():
            return irb

## 25. Orphan Protocol Cleanup (Transaction Safety)
- Problem: ถ้า endpoint ล้มหลังสร้าง Protocol (เช่น IRB duplicate) → protocol ค้างใน DB
- Symptom: Dashboard แสดง DRAFT protocol ที่ไม่มี irb_number, submit ซ้ำไม่ได้
- Solution: Wrap endpoint ด้วย try/except + cleanup:

    protocol = None
    try:
        protocol = Protocol(...)
        session.add(protocol); session.commit()
        # ... rest of logic
        return protocol
    except HTTPException:
        if protocol:
            for d in session.exec(select(Document).where(...)).all(): session.delete(d)
            for s in session.exec(select(ProtocolSubmission).where(...)).all(): session.delete(s)
            session.delete(protocol); session.commit()
        raise

- Manual cleanup script: ดูใน Backend Commands (Cleanup orphan protocols)
- เพิ่มเติม (Phase 2B.1): ต้องลบโฟลเดอร์บนดิสก์ที่เขียนไปแล้วด้วย (shutil.rmtree) ทั้งใน except block และ cleanup script ไม่เช่นนั้นจะเหลือโฟลเดอร์ว่างค้าง (เช่น REC_003-006)

## 26. Alembic Autogenerate Enum Trap
- Problem: alembic revision --autogenerate มัก generate ALTER COLUMN กลับ direction (VARCHAR → Enum)
- Symptom: Migration upgrade() พังด้วย "type X does not exist"
- Root cause: Alembic detect DB state (VARCHAR) vs model state (Enum) → สร้าง migration ที่เปลี่ยนเป็น Enum
- Solution: หลัง autogenerate ต้อง hand-edit migration:
    - ลบ op.alter_column ที่เปลี่ยน VARCHAR → Enum ออก
    - เพิ่ม op.alter_column ที่เปลี่ยน Enum → VARCHAR (ถ้าต้องการ)
    - ใช้ regex script: re.sub(r'type_=sa\.Enum\([^)]+, name=[^)]+\)', 'type_=sa.String()', content)
- Best practice: อย่า trust autogenerate สำหรับ enum columns → เขียน migration เอง

## 27. DocumentType Enum Error (Specific Case)
- Problem: "invalid input value for enum documenttype: FULL_PROTOCOL"
- Root cause: PostgreSQL enum type 'documenttype' ถูกสร้างจาก migration เก่า (ค่าไม่ครบ)
- Solution: Migration dd1789521dba เปลี่ยน document.document_type เป็น VARCHAR + DROP TYPE:

    op.alter_column('document', 'document_type',
        existing_type=sa.Enum(name='documenttype'),
        type_=sa.String(), existing_nullable=False)
    op.execute("DROP TYPE IF EXISTS documenttype CASCADE")

## 28. TanStack Router Dynamic Link (404 Fix)
- WRONG: <Link to={`/path/${id}` as any}> → 404 (route ไม่ match)
- CORRECT: <Link to="/path/$paramId" params={{ paramId: id }}> → ใช้ route file protocols.$paramId.tsx
- Rule: ต้องสร้างไฟล์ route ให้ตรงกับ to= path ด้วย $paramName ในชื่อไฟล์

## 29. Multipart Form-Data Authorization
- Problem: fetch('/api/...', { body: formData }) ไม่ส่ง Authorization header โดยอัตโนมัติ
- Solution: ต้อง set header เอง:

    const token = localStorage.getItem('access_token')
    await fetch('/api/v1/protocols/submit', {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },  // อย่า set Content-Type (browser set boundary เอง)
        body: formDataObj,
    })

- Warning: อย่า set 'Content-Type': 'multipart/form-data' เอง → จะพัง boundary

## 30. Date Format for Form Submission
- Python datetime.fromisoformat() ไม่รับ Date object จาก JS
- CORRECT: format(date, 'yyyy-MM-dd') ก่อน append → '2026-12-09'
- Backend parse: datetime.fromisoformat(value.replace('Z', '+00:00'))
- WRONG: date.toISOString() → '2026-12-09T00:00:00.000Z' (บาง parser ไม่รับ)

## 31. Upload Path Rules (NEW - 2026-12-04)
- Problem: path เดิมมีภาษาไทย + ชื่อบุคคล + ชื่อไฟล์ต้นฉบับ → เสี่ยง encoding (Windows/ZIP/URL), PDPA, และชื่อไฟล์ยาวมีอักขระพิเศษ
- Solution: path ใช้ A-Z a-z 0-9 . _ - เท่านั้น ชื่อไฟล์ต้นฉบับเก็บใน document.original_filename
- ห้ามคำนวณ path ใหม่ตอนดาวน์โหลด ใช้ document.stored_path เสมอ
- ห้าม serve โฟลเดอร์ uploads ตรง ๆ (ไม่ mount StaticFiles) ต้องผ่าน download endpoint ที่ตรวจสิทธิ์
- ทุกครั้งที่อ่านไฟล์จาก relative path ต้องผ่าน resolve_safe() (กัน path traversal)
- ถ้านักวิจัยแก้นามสกุลภายหลัง: โครงการเดิมไม่เปลี่ยน path โครงการใหม่ใช้นามสกุลใหม่

## 32. English Name Fields (NEW - 2026-12-04)
- last_name_en ใช้สร้าง surname3 ในชื่อโฟลเดอร์ ไม่ใช้ transliteration อัตโนมัติ (ผลไม่คงที่: แก้วกัลยา อาจได้ kae/kaw/kea)
- Validation ตรงกันทั้งสองฝั่ง:
    - Frontend: รับเฉพาะ A-Z a-z เว้นวรรค - '
    - Backend: Pydantic field_validator (ดูโค้ดใน Phase 2B.1 / Document Upload Structure)
- make_surname_code() ใน storage.py ตัดอักขระที่ไม่ใช่ a-z ทิ้ง เป็นด่านที่สอง
- นามสกุลสั้นกว่า 3 ตัว (Li, Wu) ใช้ได้เลย ไม่ต้อง pad
- นามสกุลชนกันได้ ไม่เป็นปัญหา เพราะ REC_seq_yy ไม่ซ้ำอยู่แล้ว suffix มีไว้ให้คนอ่านเท่านั้น
- ผู้ยื่นแทน PI: ใช้ pi_last_name_en จากฟอร์ม Step 2 ไม่ใช่นามสกุลของ current user

---

# WORKFLOW SUMMARY

## Two-Phase Workflow Overview (2026-12-04)

ระบบแบ่งการพิจารณาโครงการออกเป็น 2 ระยะ:
- ระยะที่ 1: Secretary Screening (เลขาตรวจเอกสารเบื้องต้น) - ยังไม่ส่งให้กรรมการ
- ระยะที่ 2: Review → Meeting → Decision (กรรมการอ่าน + ประชุม + ตัดสินใจ)

### Flow Diagram

    จาก Researcher ส่งโครงการ
        ↓
    [SUBMITTED]
        ↓
    ═══════════════════════════════════════════
     ระยะที่ 1: SECRETARY SCREENING (เลขาตรวจเบื้องต้น)
    ═══════════════════════════════════════════
        ↓
    เลขาตรวจสอบ: เอกสารครบไหม? ถูกต้องไหม?
        ↓
    ┌─ ไม่ครบ → [REVISION_REQUIRED] + หมายเหตุ
    │     ↓ นักวิจัยแก้ → [RESUBMITTED] → วนกลับ
    │
    └─ ครบ → [UNDER_REVIEW] ส่งให้กรรมการอ่าน
             ↓
    ═══════════════════════════════════════════
     ระยะที่ 2: REVIEW → MEETING → DECISION
    ═══════════════════════════════════════════
             ↓
    กรรมการอ่าน + ประชุม
             ↓
    เลขาสรุปผลประชุม → ตัดสินใจ:
        ├─ อนุมัติ → [APPROVED] → [ACTIVE]
        ├─ แจ้งแก้ไข → [REVISION_REQUIRED] → วนกลับ
        └─ ไม่อนุมัติ → [REJECTED]

### Phase 1 Rules: Secretary Screening
- Trigger: Researcher submit สำเร็จ → status = SUBMITTED (IRB number ถูกสร้างอัตโนมัติแล้ว)
- เลขาตรวจ: เอกสารครบตามรายการ 6.1-6.18 หรือไม่ + ข้อมูลในฟอร์มถูกต้องหรือไม่
- ผลการตรวจ:
    - ไม่ครบ/ไม่ถูกต้อง → REVISION_REQUIRED + หมายเหตุจากเลขา (นักวิจัยเห็นหมายเหตุ)
    - ครบถ้วน → UNDER_REVIEW (ส่งให้กรรมการอ่าน)
- Loop: นักวิจัยแก้ไข → RESUBMITTED → กลับเข้าสู่การตรวจของเลขาอีกครั้ง (วนจนกว่าจะครบ)
- กรรมการ (Reviewer) มองไม่เห็นโครงการจนกว่าจะผ่านระยะนี้ (status = UNDER_REVIEW)
- การยื่นแก้ไขแต่ละรอบสร้างโฟลเดอร์ใหม่ (S02_resub, S03_resub, ...) ไม่เขียนทับของเดิม

### Phase 2 Rules: Review → Meeting → Decision
- กรรมการอ่านโครงการ + ประเมิน (Evaluation Form 44 ข้อ ผ่าน token link หรือเลขาอัปโหลด PDF แทน)
- เลขา consolidate ความเห็น → ประชุมคณะกรรมการ → เลขาสรุปผลประชุม (SecretarySummary)
- มติที่ประชุม 3 ทาง:
    - อนุมัติ → APPROVED → ACTIVE (ออกใบรับรอง อายุ 1 ปี)
    - แจ้งแก้ไข → REVISION_REQUIRED → นักวิจัยแก้ → RESUBMITTED → วนกลับเข้าสู่ขั้นตอนตามความเหมาะสม
    - ไม่อนุมัติ → REJECTED (จบ)

### Status Mapping (Diagram vs Implementation)
- SUBMITTED = เริ่มระยะที่ 1
- SCREENING (ใน enum ปัจจุบัน) = เลขากำลังตรวจเอกสาร (sub-state ของระยะที่ 1)
- PENDING_ASSIGNMENT (ใน enum ปัจจุบัน) = ผ่านการตรวจแล้ว รอเลขามอบหมายกรรมการ/ประเภทการพิจารณา (sub-state ระหว่างระยะที่ 1 → 2)
- UNDER_REVIEW = กรรมการได้รับโครงการแล้ว (เริ่มระยะที่ 2)
- AWAITING_DECISION (ใน enum ปัจจุบัน) = กรรมการประเมินครบ รอประชุม/มติ
- REVISION_REQUIRED = ใช้ร่วมกันทั้งระยะที่ 1 (เอกสารไม่ครบ) และระยะที่ 2 (มติแจ้งแก้ไข) → ต้องแยกแยะจาก revision source
- APPROVED → ACTIVE: ACTIVE คือสถานะโครงการที่อนุมัติและมีใบรับรองใช้งานอยู่

### Open Items (ต้องตรวจสอบ/ตัดสินใจก่อนเริ่มทำ Phase 2C)
- ตรวจว่า ProtocolStatus enum ใน models.py มีค่า ACTIVE แล้วหรือยัง (ถ้าไม่มี ต้องเพิ่ม - เก็บเป็น String ไม่ต้องทำ migration enum)
- เพิ่มช่องบันทึกหมายเหตุของเลขา + แหล่งที่มาของ REVISION_REQUIRED (SCREENING vs MEETING) เช่น field revision_source และ revision_note (เก็บใน DB ไม่ใส่ในชื่อโฟลเดอร์)
- Secretary UI: ปุ่ม "ผ่านการตรวจ ส่งให้กรรมการ" และ "ส่งกลับแก้ไข + หมายเหตุ" ในหน้า secretary/protocols.$id.tsx
- Researcher UI: แสดงหมายเหตุจากเลขาในหน้า protocols.$protocolId.tsx และปุ่ม Resubmit (resubmit ต้องสร้างโฟลเดอร์ S{NN}_resub ใหม่)

## Protocol Lifecycle (Detailed)
DRAFT to SUBMITTED to SCREENING to PENDING_ASSIGNMENT to UNDER_REVIEW to AWAITING_DECISION to REVISION_REQUIRED to RESUBMITTED to UNDER_REVIEW to AWAITING_DECISION to APPROVED (to ACTIVE) / REJECTED

(ระยะที่ 1 Screening Loop: SUBMITTED to SCREENING to REVISION_REQUIRED to RESUBMITTED to SCREENING)

## Review Workflow
1. Researcher submits protocol + documents (6.1-6.18) → SUBMITTED
2. Phase 1: Secretary checks documents (ไม่ครบ → REVISION_REQUIRED + หมายเหตุ / ครบ → ไปต่อ)
3. Secretary assigns review type (EXPEDITED/FULL_BOARD) + assigns reviewers (active committee) → UNDER_REVIEW
4. Phase 2: Reviewers evaluate (online via token link OR PDF upload by secretary)
5. Secretary consolidates comments then creates summary letter
6. Researcher sees summary (NOT individual evaluations) then revises
7. Researcher resubmits then secretary reviews then sends to reviewers again if needed
8. Secretary summarizes then meeting then decision (APPROVE/REVISE/REJECT)
9. Certificate issued (1-year validity, QR code) → ACTIVE

## Document Upload Structure (UPDATED 2026-12-04 - PLANNED, implement in Phase 2B.1)

รูปแบบ:

    uploads/{year_BE}/{REC_seq_yy}_{surname3}/S{NN}_{submit|resub}/
      {DOC_TYPE}_v{version}_{uuid8}.pdf

ตัวอย่าง:

    uploads/
      2569/
        REC_007_69_kae/              # surname3 = นามสกุลอังกฤษ 3 ตัวแรก (Kaewkalaya → kae)
          S01_submit/                # ยื่นครั้งแรก
            FULL_PROTOCOL_v1_a1b2c3d4.pdf
            CONSENT_FORM_v1_e5f6a7b8.pdf
            QUESTIONNAIRE_v1_0a1b2c3d.pdf
            PI_CV_v1_4d5e6f70.pdf
          S02_resub/                 # แก้ไขรอบที่ 1 (หลังเลขาตีกลับ หรือหลังมติแจ้งแก้ไข)
            FULL_PROTOCOL_v2_c9d0e1f2.pdf
          S03_resub/                 # แก้ไขรอบที่ 2

กฎ:
- surname3 = นามสกุลอังกฤษ 3 ตัวแรก (a-z พิมพ์เล็ก) จาก pi_last_name_en ในฟอร์ม Step 2, ถ้าว่างใช้ "xxx" (ด่านสุดท้ายเท่านั้น; UI ต้องบังคับกรอกก่อนยื่น)
- S01 = submit (ยื่นครั้งแรก), S02+ = resub (ยื่นแก้ไข) ตัวเลขตรงกับ submission_no
- แหล่งที่มาของการแก้ไข (เลขาตีกลับ vs มติที่ประชุม) เก็บใน DB (revision_source) ไม่ใส่ในชื่อโฟลเดอร์
- เก็บ path จริงใน document.stored_path (relative จาก uploads/) ห้ามคำนวณใหม่ตอนดาวน์โหลด
- เก็บชื่อไฟล์ต้นฉบับใน document.original_filename
- ดาวน์โหลดผ่าน endpoint ที่ตรวจสิทธิ์ + resolve_safe() เท่านั้น
    - สิทธิ์: นักวิจัยเจ้าของโครงการ, เลขา, กรรมการที่ได้รับมอบหมาย (เฉพาะ status UNDER_REVIEW ขึ้นไป), admin
- โฟลเดอร์เดิม (REC_001-007 พร้อมชื่อไทยและ 01-protocol) เป็นข้อมูลทดสอบ ให้ลบแล้ว seed ใหม่ ไม่ต้อง migrate

### storage.py (NEW - backend/app/core/storage.py)

    import re
    import uuid
    from pathlib import Path

    UPLOAD_ROOT = Path("uploads").resolve()
    SAFE_NAME = re.compile(r"[^A-Za-z0-9._-]")
    ALPHA_ONLY = re.compile(r"[^a-z]")


    def make_surname_code(last_name_en: str | None, length: int = 3) -> str:
        """นามสกุลอังกฤษ → ตัวพิมพ์เล็ก a-z ล้วน 3 ตัวแรก (fallback = 'xxx')"""
        cleaned = ALPHA_ONLY.sub("", (last_name_en or "").lower())
        return cleaned[:length] if cleaned else "xxx"


    def build_protocol_folder_name(irb_number: str, surname_code: str) -> str:
        """'REC 007/69' + 'kae' → 'REC_007_69_kae'"""
        base = SAFE_NAME.sub("_", irb_number.replace(" ", "_").replace("/", "_"))
        return f"{base}_{surname_code}"


    def build_submission_folder_name(submission_no: int) -> str:
        """1 → 'S01_submit', 2+ → 'S02_resub'"""
        kind = "submit" if submission_no == 1 else "resub"
        return f"S{submission_no:02d}_{kind}"


    def build_submission_dir(
        year_be: int,
        irb_number: str,
        last_name_en: str | None,
        submission_no: int,
    ) -> Path:
        path = (
            UPLOAD_ROOT
            / str(year_be)
            / build_protocol_folder_name(irb_number, make_surname_code(last_name_en))
            / build_submission_folder_name(submission_no)
        )
        path.mkdir(parents=True, exist_ok=True)
        return path


    def build_stored_filename(doc_type: str, version: int, original: str) -> str:
        ext = Path(original).suffix.lower()
        return f"{doc_type}_v{version}_{uuid.uuid4().hex[:8]}{ext}"


    def to_relative(full_path: Path) -> str:
        """เก็บลง document.stored_path"""
        return full_path.resolve().relative_to(UPLOAD_ROOT).as_posix()


    def resolve_safe(relative: str) -> Path:
        """ป้องกัน path traversal ตอนดาวน์โหลด"""
        full = (UPLOAD_ROOT / relative).resolve()
        if not full.is_relative_to(UPLOAD_ROOT):
            raise ValueError("Invalid path")
        return full

### Validation สำหรับ English Name (models.py)

    import re
    from pydantic import field_validator
    from sqlmodel import Field, SQLModel

    LATIN_NAME = re.compile(r"[A-Za-z][A-Za-z\s\-']*")


    class UserUpdateMe(SQLModel):
        first_name_en: str | None = Field(default=None, max_length=60)
        last_name_en: str | None = Field(default=None, max_length=60)

        @field_validator("first_name_en", "last_name_en")
        @classmethod
        def only_latin(cls, v: str | None) -> str | None:
            if v is None or v.strip() == "":
                return None
            v = v.strip()
            if not LATIN_NAME.fullmatch(v):
                raise ValueError("ใช้ได้เฉพาะตัวอักษรภาษาอังกฤษ")
            return v

## Secretary Dashboard Features
- Pre-Meeting Tasks: Projects ready for meeting (reviewers completed)
- Follow-up Tracking: Expiring in 2 months (red), Due in 1 month (yellow), Completed (green)
- Statistics: Overall counts (Total, Draft, Submitted, Under Review, Approved, Rejected)
- Meeting Management: Create meeting, add agenda items
- Correspondence: Generate letters with running number สธ. 0315.2 (40.1)/...
- Screening Queue (planned): รายการโครงการสถานะ SUBMITTED/RESUBMITTED รอเลขาตรวจเอกสาร

## Researcher Dashboard Features
- Statistics: Total, Draft, Under Review, Approved, Revision Required
- Upcoming Meetings: List of scheduled meetings
- Expiring Protocols: Projects with expiry_date within 90 days
- Profile Settings: Manage Degree, Major Field, Institution, Dept, Org with "Other" options (planned: + ชื่อ/นามสกุลภาษาอังกฤษ)
- Multi-step Submission Form (6 sections) with auto-fill from profile
- Protocol Detail Page: แสดงข้อมูลครบทุก step + เอกสารแนบ + submission info

---

# FORM STRUCTURES

## Submission Form (6 Sections)
1. Protocol Identification - IRB number, title (TH/EN), sponsor, thesis flag
2. Investigator - PI name, pi_last_name_en (planned, required, auto-fill จากโปรไฟล์แต่แก้ได้), degree, major_field, institution, department, contact (Auto-filled from Settings)
3. Research Protocol - Design (select), methods (select), duration (date picker), site, other REC review, clinical trial registration
4. Subjects & Recruitment - Subject types (select), recruitment methods, consent person, expected count, incentives, compensation
5. DSMB - Yes/No
6. Documents - 6.1-6.18 checklist (PDF upload, versioning)

## Evaluation Form (4 Sections, 44 Items)
- Section A: Scientific Value (17 items) - Rationale, literature, objectives, design, population, sample size, inclusion/exclusion, grouping, methods, control, devices, measurements, monitoring, specimens, follow-up, statistics
- Section B: Ethical Issues (9 items) - Vulnerable groups, protection, risks, embryo/fetus, prevention measures, community risks, benefits (direct/indirect/societal)
- Section C: Informed Consent (15 items) - Recruitment, consent process, purpose, funding, procedures, risks, benefits, voluntary, alternatives, withdrawal, compensation, confidentiality, contact info, consent method, child consent
- Section D: Investigator Qualification (3 items) - Background/experience, ethics training, COI
- Overall Decision: Approve / Approve with revision / Request clarification / Reject

---

# HOW TO CONTINUE (For AI Chat)

When starting a new chat, read this file and:

1. Check current status: Phase 2B COMPLETE (Researcher submission workflow fully functional)
2. Read "Two-Phase Workflow Overview" (Phase 1 Secretary Screening, Phase 2 Review → Meeting → Decision) before touching status logic
3. Read "Document Upload Structure" and Notes #31-#32 before touching file upload code
4. Next immediate task: Phase 2B.1 (Upload Path Refactor + English Name Fields) - ดู checklist ใน NEXT STEPS
5. After Phase 2B.1: Start Phase 2C Reviewer Dashboard
6. Create frontend/src/routes/_layout/reviewer/route.tsx (Layout + Auth Guard for REVIEWER role)
7. Create frontend/src/routes/_layout/reviewer/index.tsx (My Assignments list - แสดงเฉพาะโครงการ UNDER_REVIEW ที่ assign ให้ reviewer คนนั้น)
8. Create frontend/src/routes/reviewer/evaluations.$evalToken.tsx (Public evaluation form, NO auth guard)
9. Build 44-item evaluation form (Section A/B/C/D) with JSON storage
10. Extend backend/app/api/routes/evaluations.py with token-based GET/POST endpoints
11. Implement draft auto-save (localStorage + periodic sync)
12. Follow theme-aware classes (bg-background, bg-card, text-foreground)

Key files to create/modify (Phase 2B.1):
- backend/app/core/storage.py - NEW (path helpers)
- backend/app/models.py - EDIT (User EN names, Document.stored_path/original_filename, validators)
- backend/alembic/versions/xxxx_add_en_names_and_document_paths.py - NEW (sa.String, nullable)
- backend/app/seed_users.py - EDIT (EN names for researchers)
- backend/app/api/routes/protocols.py - EDIT (/submit uses storage.py + rollback ลบโฟลเดอร์)
- backend/app/api/routes/documents.py - NEW (download endpoint + permission check)
- frontend/src/routes/_layout/settings.tsx - EDIT (EN name fields)
- frontend/src/routes/_layout/researcher/submit.tsx - EDIT (pi_last_name_en, block submit if empty)

Key files to create/modify (Phase 2C):
- frontend/src/routes/_layout/reviewer/route.tsx - NEW (layout + guard)
- frontend/src/routes/_layout/reviewer/index.tsx - NEW (assignments list)
- frontend/src/routes/reviewer/evaluations.$evalToken.tsx - NEW (public form)
- frontend/src/components/Reviewer/EvaluationForm.tsx - NEW (44 items)
- backend/app/api/routes/evaluations.py - EXTEND (token endpoints)
- PROJECT_CONTEXT.md - UPDATE after each phase

Critical reminders:
- Public evaluation page ต้องไม่มี auth guard (ใช้ token เป็น auth)
- Token expiry 30 days → validate token_expires_at ใน backend
- Draft auto-save → PATCH /evaluations/{id} with partial JSON
- Use Suspense + useSuspenseQuery pattern
- Use theme-aware classes (no hardcoded colors; สี badge ต้องมีคู่ dark:)
- Reviewer ต้องไม่เห็นโครงการที่ยังอยู่ในระยะที่ 1 (SUBMITTED/SCREENING/REVISION_REQUIRED จากการตรวจของเลขา)
- ห้ามต่อ path ไฟล์เอง ใช้ storage.py และเก็บ stored_path ใน DB
- ส่งไฟล์ให้ AI ดูก่อนขอให้แก้ และให้ AI ส่งกลับทั้งไฟล์พร้อม path เต็ม

---

# TROUBLESHOOTING GUIDE

## Issue: "type already exists" during migration
Solution: Use sa.String() instead of sa.Enum() in migration file, keep StrEnum in models.py

## Issue: "relation already exists" during migration
Solution: Add DROP TABLE IF EXISTS CASCADE at start of migration upgrade()

## Issue: "column already exists" during migration
Solution: DB state corrupted - do nuclear reset: docker compose down -v && docker compose up -d db

## Issue: "Mapper has no property" error
Solution: Check relationship is in correct class (Protocol not ProtocolPublic), verify back_populates matches

## Issue: Alembic version tracking broken
Solution: Never manually INSERT into alembic_version. If broken: nuclear reset DB.

## Issue: seed_users.py fails with "relation does not exist"
Solution: Migration didn't complete successfully. Check alembic upgrade head output.

## Issue: Frontend gets 404 for /api/v1/users/me or /api/v1/secretary/*
Solution: Check if prefix is duplicated in main.py and route file. Also ensure Vite is running on correct port (5173) and cache is cleared.

## Issue: "useAuth.getState is not a function"
Solution: useAuth is a React Hook (Context), not a Zustand store. Use useEffect inside the component to check auth, or access localStorage directly.

## Issue: Seed script "No module named app.seed_demo_data"
Solution: Ensure the script is inside backend/app/ folder, or run python seed_demo_data.py from backend root.

## Issue: Expiry Date not showing on Researcher Dashboard
Solution: Ensure ProtocolPublic in models.py includes expiry_date and next_follow_up_date. Restart Backend and Generate Client.

## Issue: User Profile "Other" value not saving
Solution: Check frontend logic: if selected == 'Other', send field_other value as field in payload. Ensure Backend User model accepts long strings for these fields.

## Issue: Settings page shows "ฟังก์ชันอัปเดตโปรไฟล์ยังไม่พร้อมใช้งาน"
Solution: Add updateUserMutation to useAuth.tsx using UsersService.updateUserMe({ body: data }). Invalidate currentUser query after success.

## Issue: Dark mode not working (white background persists)
Solution: Check Layout routes (researcher/route.tsx, secretary/route.tsx) for hardcoded bg-gray-50. Replace with bg-background. Ensure ThemeProvider wraps app in main.tsx.

## Issue: Components still white in dark mode
Solution: Replace hardcoded colors with CSS variables: bg-white -> bg-card, bg-gray-50 -> bg-muted/50, text-gray-900 -> text-foreground, text-gray-500 -> text-muted-foreground.

## Issue: Appearance menu stays white in dark mode
Solution: Update dropdown-menu.tsx to use bg-popover/text-popover-foreground (CSS variables) instead of bg-white.

## Issue: Status badge อ่านไม่ออกใน dark mode
Solution: เพิ่มคลาสคู่ dark: เช่น bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300 (ดู Style Guide ข้อ 11)

## Issue: "Unexpected end of JSON input" on fetch
Solution: Vite proxy ไม่ถูก set → request ไป localhost:5173 ได้ HTML ไม่ใช่ JSON. Add proxy in vite.config.ts (see Note #20).

## Issue: "body stream already read" on Response
Solution: เรียก response.json() แล้ว response.text() ซ้ำ. อ่าน text() ครั้งเดียวแล้ว parse เอง (see Note #21).

## Issue: POST /protocols/submit returns 500 "Internal Server Error"
Solution: Check backend log:

    tail -50 /tmp/backend.log

Common causes:
- Field not in model → use JSON in cover_letter (Note #22)
- FK order wrong → Submission before Documents (Note #23)
- IRB duplicate → sync counter + retry (Note #24)
- Enum value invalid → check migration dd1789521dba (Note #27)
- Path/storage error → ตรวจ storage.py, สิทธิ์เขียนโฟลเดอร์ uploads/ (Note #31)

## Issue: "duplicate key value violates unique constraint ix_protocol_irb_number"
Solution: sequence_counter ไม่ sync กับข้อมูลจริง. Use generate_irb_number() with sync max + retry (Note #24). Run cleanup script for orphan protocols (Note #25).

## Issue: Protocol ค้างใน DB (DRAFT, ไม่มี irb_number)
Solution: Run cleanup script (Backend Commands → Cleanup orphan protocols). Prevent future occurrences with try/except rollback in endpoint.

## Issue: โฟลเดอร์ว่างค้างใน uploads/ (เช่น REC_003-006)
Solution: เกิดจาก endpoint ล้มหลังสร้างโฟลเดอร์ หรือ cleanup ลบแค่ DB. ใช้คำสั่ง find ... -empty -delete ใน Backend Commands และใช้ cleanup script เวอร์ชันใหม่ที่ลบโฟลเดอร์ด้วย (Note #25).

## Issue: ชื่อโฟลเดอร์ลงท้ายด้วย _xxx
Solution: ผู้ใช้ยังไม่กรอก pi_last_name_en / last_name_en. ตรวจว่า submit.tsx บังคับกรอกก่อนยื่น และ seed_users.py ใส่ค่าให้ผู้ใช้ทดสอบแล้ว (Note #32).

## Issue: ดาวน์โหลดไฟล์ไม่เจอหลังผู้ใช้แก้นามสกุล
Solution: ต้องใช้ document.stored_path จาก DB เสมอ ห้ามสร้าง path ใหม่จากโปรไฟล์ปัจจุบัน (Note #31).

## Issue: "invalid input value for enum documenttype"
Solution: PostgreSQL enum type จำกัดค่า. Run migration dd1789521dba (change to VARCHAR). See Note #27.

## Issue: Alembic autogenerate creates wrong direction (VARCHAR → Enum)
Solution: Hand-edit migration file. Remove op.alter_column that changes to Enum. Use regex script to replace sa.Enum(...) with sa.String(). See Note #26.

## Issue: Detail page shows 404 when clicking "ดูรายละเอียด"
Solution: Route file ยังไม่มี. Create protocols.$protocolId.tsx + use Link to="/path/$paramId" params={{ paramId: id }}. Restart Vite to regenerate routeTree. See Note #28.

## Issue: Multipart upload 401 Unauthorized
Solution: fetch() with FormData ไม่ส่ง Authorization header อัตโนมัติ. Set headers: { Authorization: Bearer ${token} } เอง. อย่า set Content-Type. See Note #29.

## Issue: Date field ส่งแล้ว backend parse ไม่ได้
Solution: JS Date.toISOString() ได้ format ที่บาง parser ไม่รับ. ใช้ format(date, 'yyyy-MM-dd') ก่อน append. Backend: datetime.fromisoformat(value.replace('Z', '+00:00')). See Note #30.

## Issue: Vite proxy ไม่ทำงานหลังแก้ vite.config.ts
Solution: ต้อง restart Vite (ไม่ auto-reload config). Run: pkill -f vite && rm -rf node_modules/.vite && bun run dev.

---

# USER CONTEXT
- Name: lbch dev team (Aidan)
- Role: Public Health Professional (Senior Level / นักวิชาการสาธารณสุขชำนาญการ)
- Affiliation: Regional Cancer Hospital, Central Thailand
- Goal: Senior Professional Level (ชำนาญการพิเศษ) via IRB system research
- Tools: Zotero (references), Obsidian (notes), Positron (IDE), Miniconda (env management), VS Code (WSL: Ubuntu)
- Research Focus: Care models for end-stage cancer patients
- Collaboration: Works with nurses, uses SEM/Path Analysis in R
- Committee Role: Ethics Committee / Research Committee member, doctoral advisor in epidemiology

---

# REFERENCE DOCUMENTS
- 03แบบยื่นขอรับการพิจารณาจริยธรรมการวิจัย.docx - Submission form (6 sections)
- 01_แบบประเมิน.pdf - Evaluation form (4 sections, 44 items)
- หนังสือรับรอง.pdf - Certificate template (REC 001/68, 1-year validity)

---

# PROJECT STRUCTURE

    irb-system/
    ├── backend/
    │   ├── app/
    │   │   ├── api/routes/
    │   │   │   ├── protocols.py (Phase 2B: +submit, +detail endpoints)
    │   │   │   ├── meetings.py
    │   │   │   ├── meeting_rooms.py
    │   │   │   ├── users.py
    │   │   │   ├── login.py
    │   │   │   ├── evaluations.py (COMPLETED)
    │   │   │   ├── secretary.py (COMPLETED)
    │   │   │   └── documents.py (PLANNED: download endpoint + permission check)
    │   │   ├── models.py (Phase 2A models + User profile fields)
    │   │   ├── seed_demo_data.py
    │   │   ├── core/
    │   │   │   ├── db.py
    │   │   │   ├── security.py
    │   │   │   ├── config.py
    │   │   │   └── storage.py (PLANNED: upload path helpers)
    │   │   ├── alembic/versions/
    │   │   │   ├── c46d9e1ced2e_add_evaluation_secretary_summary_.py
    │   │   │   ├── 800e443d8029_add_user_profile_fields.py
    │   │   │   └── dd1789521dba_change_document_type_to_varchar.py
    │   │   └── seed_users.py
    │   ├── uploads/ (gitignored, .gitkeep tracked)
    │   │   └── {year_BE}/{REC_seq_yy}_{surname3}/S{NN}_{submit|resub}/
    │   └── .env
    ├── frontend/
    │   ├── vite.config.ts (+proxy /api → localhost:8000)
    │   ├── tailwind.config.js (darkMode: ["class"])
    │   ├── src/
    │   │   ├── main.tsx (ThemeProvider wrapper)
    │   │   ├── index.css (CSS variables for light/dark)
    │   │   ├── routes/_layout/
    │   │   │   ├── route.tsx (Main layout with Sidebar)
    │   │   │   ├── admin/
    │   │   │   │   ├── route.tsx
    │   │   │   │   ├── index.tsx
    │   │   │   │   └── meeting-rooms.tsx
    │   │   │   ├── meetings.tsx
    │   │   │   ├── meetings.$meetingId.tsx
    │   │   │   ├── protocols.tsx
    │   │   │   ├── researcher/
    │   │   │   │   ├── route.tsx (bg-background)
    │   │   │   │   ├── index.tsx (useSuspenseQuery + dark mode)
    │   │   │   │   ├── submit.tsx (6-step form + API integration)
    │   │   │   │   └── protocols.$protocolId.tsx (detail page)
    │   │   │   ├── secretary/
    │   │   │   │   ├── route.tsx (bg-background)
    │   │   │   │   ├── index.tsx
    │   │   │   │   ├── protocols.tsx
    │   │   │   │   └── protocols.$id.tsx
    │   │   │   └── settings.tsx (User Profile Settings)
    │   │   ├── components/
    │   │   │   ├── Sidebar/AppSidebar.tsx (Appearance menu + role-based)
    │   │   │   ├── Meetings/
    │   │   │   ├── Secretary/
    │   │   │   ├── Researcher/
    │   │   │   │   ├── ResearcherStatistics.tsx (dark mode)
    │   │   │   │   ├── UpcomingMeetings.tsx (dark mode)
    │   │   │   │   └── ExpiringProtocols.tsx (dark mode)
    │   │   │   └── ui/ (shadcn components, dark-mode aware)
    │   │   ├── hooks/
    │   │   │   ├── useAuth.tsx (updateUserProfile mutation)
    │   │   │   └── useTheme.tsx (ThemeProvider + useTheme)
    │   │   └── client/ (auto-generated by openapi-ts)
    │   └── openapi.json
    ├── PROJECT_CONTEXT.md (this file - update regularly!)
    └── docker-compose.yml

---

END OF CONTEXT