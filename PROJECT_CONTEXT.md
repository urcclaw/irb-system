
"**ช่วยสร้างไฟล์** `PROJECT_CONTEXT.md` **โดยมีเงื่อนไขดังนี้:**

- ส่งออกมาเป็น **Code Block เดียว** (Single Code Block) เท่านั้น
- หากมีตัวอย่างโค้ด (R/Python/JS/Bash) ให้ใช้ **การย่อหน้า 4 spaces** แทนการครอบด้วย **Backtick**

PROJECT_CONTEXT.md: IRB System - Project Context & Handover Document

Last Updated: 2026-12-14 (18:45 ICT)
Current Phase: Phase 2A COMPLETE → Phase 2B IN PROGRESS (Researcher CRUD + Team + GCP)
Branch: master
Latest Commit: 5cdb81b feat: replace FastAPI branding with IRB System (logo, titles, footer)
Migration Version: be6981d9ae3b (init irb models all-fk)
Base Template: https://github.com/fastapi/full-stack-fastapi-template
GitHub: https://github.com/urcclaw/irb-system
Development Approach: Approach A (Extend Template) — approved 2026-12-14
Environment: WSL2 Ubuntu-24.04 (user: sa) + Kiri 0.3.2 (Docker engine via WSL integration)

---

# 1. PROJECT OVERVIEW

ระบบคณะกรรมการวิจัยประจำสถาบัน (Institutional Review Board System) สำหรับโรงพยาบาลมะเร็งลพบุรี (Regional Cancer Hospital, Central Thailand)

ผู้พัฒนาหลัก: Aidan (นักวิชาการสาธารณสุขชำนาญการ / lbch dev team)
เป้าหมายวิจัย: ขอตำแหน่งชำนาญการพิเศษ ผ่านระบบ IRB ที่พัฒนาขึ้นเอง
เครื่องมือ: Zotero (references), Obsidian (notes), Positron / VS Code (IDE), Miniconda (env), WSL2 Ubuntu-24.04, Kiri (container runtime)
คณะกรรมการ: Ethics Committee / Research Committee member, doctoral advisor in epidemiology
ความร่วมมือ: ทำงานร่วมกับพยาบาล, ใช้ SEM/Path Analysis ใน R

---

# 1.5 DEVELOPMENT APPROACH

Selected Strategy: Approach A — Extend Template

เหตุผลที่เลือก:
- มี Phase 2 IN PROGRESS อยู่แล้ว → ต้อง deploy ให้เร็ว
- ทีมพัฒนาขนาดเล็ก (Aidan + นักศึกษา) → ไม่ควรเริ่มจากศูนย์
- Infrastructure พร้อม (Kiri + Docker Compose) → ใช้ deployment ที่มีอยู่แล้ว
- Template มี dependabot + CI/CD → ลดภาระ maintenance
- IRB ต้องการ audit trail + secure → template มี foundation ดี

หลักการ:
- ใช้ full-stack-fastapi-template เป็น base
- ลบ Item model + UI ที่ไม่ใช้ (ทำแล้วใน Phase 1)
- เพิ่ม IRB domain models (16 tables ทำแล้วใน Phase 1)
- เพิ่ม roles: researcher, reviewer, ethics_committee (ทำแล้วใน seed_users.py)
- เพิ่ม workflow state machine สำหรับ review process (Phase 2B+)
- เพิ่ม file upload + audit trail (Phase 2B.1+)
- เพิ่ม i18n (ไทย/อังกฤษ) (Phase 5)

ข้อจำกัดที่ยอมรับ:
- Technical debt จาก code ที่ไม่ใช้ (เช่น default UI components)
- ต้องเรียนรู้โครงสร้าง template ก่อนแก้ไข
- บาง features ของ template อาจไม่ตรงกับ IRB workflow 100%

---

# 2. TECH STACK

Backend
- Python 3.14 + FastAPI + SQLModel (SQLAlchemy 2.0)
- PostgreSQL 18 (Docker via Kiri)
- Alembic (migrations)
- Argon2 password hashing
- uv (package manager)

Frontend
- React 18 + TanStack Router (file-based)
- Tailwind CSS + shadcn/ui (Radix UI)
- @tanstack/react-query
- openapi-ts v0.97+ (API client)
- Bun (runtime + build)
- Vite (dev server + proxy)

Infrastructure
- Kiri 0.3.2 (container runtime, WSL2 backend)
- Docker Compose (db, backend, proxy/traefik, mailpit)
- Traefik v3.7 (reverse proxy, port 80)
- Mailpit (SMTP testing, port 8025)
- Git (Y-shaped workflow)
- WSL2 Ubuntu-24.04 (development environment, user: sa)

---

# 2.5 ARCHITECTURE DECISIONS

Database Design
- Enum fields: เก็บเป็น String (VARCHAR) ไม่ใช่ PostgreSQL ENUM → หลีกเลี่ยง migration conflicts
- Python StrEnum: ใช้สำหรับ type safety ที่ application layer
- JSON fields: เก็บ form data ที่ไม่มีใน model (เช่น cover_letter, enrollment_data, change_summary)
- Audit trail: ทุกการเปลี่ยนแปลงสำคัญบันทึกใน auditlog table

File Storage
- Path structure: uploads/{year_BE}/{REC_seq_yy}_{surname3}/S{NN}_{submit|resub}/
- Stored path: เก็บ relative path ใน DB (document.stored_path) → ห้ามคำนวณใหม่ตอนดาวน์โหลด
- Original filename: เก็บแยกใน document.original_filename (สำหรับ display)
- Security: ใช้ resolve_safe() ป้องกัน path traversal, ตรวจสอบสิทธิ์ก่อนดาวน์โหลด
- Naming: ใช้อักษรอังกฤษล้วน (A-Z a-z 0-9 . _ -) → หลีกเลี่ยง encoding issues + PDPA

API Design
- Response format: { data: [...], count: N } (envelope pattern)
- Error handling: HTTPException + status_code + detail
- Validation: Pydantic field_validator ที่ backend (ไม่เชื่อ frontend อย่างเดียว)
- Transaction safety: try/except + rollback สำหรับ multi-step writes

Frontend Architecture
- File-based routing: TanStack Router (route.tsx = layout + guard, index.tsx = default child)
- API client: Auto-generated จาก OpenAPI (openapi-ts v0.97+)
- State management: TanStack Query (useSuspenseQuery + Suspense pattern)
- Theme: CSS variables (bg-background, text-foreground) → automatic dark mode
- Auth guard: useEffect ใน layout component (ไม่ใช้ beforeLoad)

Deployment
- Local development: Docker Compose (db, backend, proxy/traefik, mailpit)
- Production: Docker Compose (self-hosted) หรือ FastAPI Cloud
- CI/CD: GitHub Actions (auto test + deploy)
- Container runtime: Kiri (WSL2 integration, socket at /mnt/wsl/kiri/sockets/Ubuntu-24.04/docker.sock)

---

# 3. FORMS OVERVIEW (5 Types)

ระบบ IRB มีแบบฟอร์มหลัก 5 ประเภท เก็บใน reference/forms/ (local only, gitignored):

| # | ไฟล์ | ชื่อฟอร์ม | ผู้ใช้ | Phase |
|---|---|---|---|---|
| 1 | (docx เดิม) | แบบยื่นขอรับการพิจารณา (Submission Form) | นักวิจัย | Phase 2B |
| 2 | 01_evaluation_form.pdf | แบบประเมิน (Evaluation Form) | กรรมการ | Phase 2C |
| 3 | 02_renewal.pdf | แบบรายงานความก้าวหน้า/ต่ออายุ (Continuing Report) | นักวิจัย | Phase 4 |
| 4 | 03_amendment.pdf | แบบแก้ไขเพิ่มเติม (Amendment Form) | นักวิจัย | Phase 4 |
| 5 | 04_close.pdf | แบบปิดโครงการ (Final Report Form) | นักวิจัย | Phase 4 |

หมายเหตุ: ไฟล์ 03แบบยื่นขอรับการพิจารณาจริยธรรมการวิจัย.docx ยังอยู่ใน reference/forms/ แต่ไม่ได้แสดงใน screenshot ล่าสุด

---

# 4. FORM STRUCTURES (รายละเอียดทั้ง 5 แบบฟอร์ม)

## 4.1 Submission Form (6 Sections) - Phase 2B

Protocol Identification - IRB number, title (TH/EN), sponsor, thesis flag
Investigator - PI name, pi_last_name_en (required), degree, major_field, institution, department, contact (Auto-filled from Settings)
Research Protocol - Design (select), methods (select), duration (date picker), site, other REC review, clinical trial registration, report_frequency_months (3/6/12)
Subjects & Recruitment - Subject types (select), recruitment methods, consent person, expected count, incentives, compensation
DSMB - Yes/No
Documents - 6.1-6.18 checklist (PDF upload, versioning)

## 4.2 Evaluation Form (4 Sections, 44 Items) - Phase 2C

Section A: Scientific Value (17 items) - Rationale, literature, objectives, design, population, sample size, inclusion/exclusion, grouping, methods, control, devices, measurements, monitoring, specimens, follow-up, statistics
Section B: Ethical Issues (9 items) - Vulnerable groups, protection, risks, embryo/fetus, prevention measures, community risks, benefits (direct/indirect/societal)
Section C: Informed Consent (15 items) - Recruitment, consent process, purpose, funding, procedures, risks, benefits, voluntary, alternatives, withdrawal, compensation, confidentiality, contact info, consent method, child consent
Section D: Investigator Qualification (3 items) - Background/experience, ethics training, COI
Overall Decision: Approve / Approve with revision / Request clarification / Reject

## 4.3 Renewal / Continuing Report Form - Phase 4

ส่วนที่ 1: บันทึกข้อความ
Cover letter ถึงประธาน IRB
ชื่อโครงการ (TH/EN), เลขโครงการ, วันที่รับรองเดิม
เอกสารแนบ: แบบรายงาน + เอกสารประกอบ + ไฟล์ข้อมูล

ส่วนที่ 2: ข้อมูลโครงการ (auto-fill)
หมายเลขโครงการ, วันที่รับรอง
ชื่อโครงการ (TH/EN)
ผู้วิจัยหลัก, เบอร์โทร, Email, ฝ่าย, Sponsor, Sponsor Study Code

ส่วนที่ 3: ความถี่และช่วงเวลารายงาน
ความถี่: ☐ ทุก 3 เดือน ☐ ทุก 6 เดือน ☐ ทุก 12 เดือน
รายงานครั้งที่: ...............
ช่วงเวลาที่รายงาน: ............... ถึง ...............

ส่วนที่ 4: สถานการณ์การดำเนินการวิจัย (Enrollment Numbers - 8 items)
1.1 ดำเนินการวิจัยแล้วหรือไม่: ☐ เริ่มดำเนินการแล้ว ☐ ไม่ได้เริ่มดำเนินการ
1.2 จำนวนผู้เข้ารับการวิจัยที่ต้องการ (Number of required participants)
1.3 จำนวนผู้ที่ให้ความยินยอมเข้ารับการวิจัย (Number of consented participants)
1.4 จำนวนผู้เข้ารับการวิจัยที่ไม่ผ่านการคัดกรอง (Number of screen-fail participants)
1.5 จำนวนผู้เข้ารับการวิจัยที่ถอนตัวออกจากโครงการ (Number of withdrew participants)
1.6 จำนวนผู้เข้ารับการวิจัยที่เสียชีวิต (Number of dead participants)
1.7 จำนวนผู้เข้ารับการวิจัยที่อยู่ในระหว่างการรักษา (Number of active participants)
1.8 จำนวนผู้เข้ารับการวิจัยที่อยู่ในระหว่างการติดตาม (Number of follow-up participants)
1.9 จำนวนผู้เข้ารับการวิจัยที่เสร็จสิ้นการวิจัย (Number of completed or inactive participants)

ส่วนที่ 5: เหตุการณ์ไม่พึงประสงค์
2.1 มี SAE/SUSAR ที่ยังไม่ได้รายงานหรือไม่: ☐ ไม่มี ☐ มี (แนบ AF 01-18)
2.2 มีเหตุการณ์ไม่คาดคิดที่ยังไม่ได้รายงานหรือไม่: ☐ ไม่มี ☐ มี (แนบ AF 01-15)

ส่วนที่ 6: การดำเนินการวิจัย
3.1 Protocol Violation: ☐ ไม่มี ☐ มี (แนบ AF 01-15)
3.2 Protocol Deviation: ☐ ไม่มี ☐ มี (แนบ AF 01-15)
3.3 เปลี่ยนแปลงผู้รับผิดชอบ: ☐ ไม่มี ☐ มี (แนบ AF 01-12)
3.4 เปลี่ยนแปลงเอกสาร: ☐ ไม่มี ☐ มี (แนบ AF 01-12)
3.5 ผู้เข้ารับการวิจัยร้องเรียน: ☐ ไม่มี ☐ มี (แนบ AF 01-16)

ส่วนที่ 7: หัวข้อการวิจัย
4.1 ความรู้ใหม่ที่เกี่ยวข้อง: ☐ ไม่มี ☐ มี
4.2 ข้อมูลความเสี่ยง/ประโยชน์เพิ่มเติม: ☐ ไม่มี ☐ มี
4.3 ข่าวที่เกี่ยวข้อง: ☐ ไม่มี ☐ มี

ส่วนที่ 8: สรุปผลการวิจัยเบื้องต้น
Textarea สำหรับสรุปผลการวิจัยตามวัตถุประสงค์

## 4.4 Amendment Form - Phase 4

ส่วนที่ 1: บันทึกข้อความ
Cover letter ขอปรับปรุงแก้ไขโครงการวิจัยที่ผ่านการรับรอง

ส่วนที่ 2: ข้อมูลโครงการ (auto-fill)
เหมือน Renewal

ส่วนที่ 3: ส่วนใดของการวิจัยที่มีการเปลี่ยนแปลง (Multi-select checkboxes)
1.1 โครงร่างการวิจัย:
☐ ประชากรที่ศึกษา
☐ เกณฑ์คัดเข้า
☐ เกณฑ์คัดออก
☐ ขนาดตัวอย่าง
☐ ขั้นตอนการวิจัย
☐ วิธีทดสอบหรือวิธีเก็บข้อมูล
☐ แบบบันทึกข้อมูลหรือแบบสอบถาม
☐ แผนการวิเคราะห์ข้อมูล
☐ อื่นๆ ระบุ

1.2 Clinical Setting:
☐ การเปลี่ยนแปลงสถานที่วิจัย
☐ การเปลี่ยนแปลงหัวหน้าโครงการ
☐ การเปลี่ยนแปลงทีมวิจัย
☐ การเปลี่ยนแปลงผู้ประสานงานวิจัย (CRO, CRA)
☐ การเปลี่ยนแปลงผู้สนับสนุนการวิจัย
☐ การเปลี่ยนแปลงสัญญาการรับประกัน
☐ สัญญา ข้อตกลงการส่งมอบวัสดุ
☐ อื่นๆ ระบุ

1.3 รายละเอียดเกี่ยวกับผลิตภัณฑ์วิจัย:
☐ การเปลี่ยนแปลงคู่มือนักวิจัย
☐ การจัดรูปเล่มใหม่ของเอกสารที่เกี่ยวข้อง
☐ การแก้ไขการสะกดคำเฉพาะที่เกิดจากพิมพ์ผิด
☐ อื่นๆ ระบุ

1.4 การขอความยินยอม:
☐ การแก้ไขเนื้อหาคำชี้แจงและแบบยินยอม
☐ การแก้ไขการสะกดคำเฉพาะที่เกิดจากพิมพ์ผิด
☐ แผ่นป้ายหรือแผ่นพับประชาสัมพันธ์โครงการ
☐ บัตรประจำตัวผู้เข้ารับการวิจัย
☐ อื่นๆ ระบุ

1.5 เอกสารเพิ่มเติม: โปรดระบุ

ส่วนที่ 4: ผลกระทบด้านการเสี่ยงและประโยชน์
ความเสี่ยง: ☐ เพิ่มขึ้น ☐ เท่าเดิม ☐ ลดลง
ประโยชน์: ☐ เพิ่มขึ้น ☐ เท่าเดิม ☐ ลดลง

ส่วนที่ 5: ผลกระทบต่อการขอความยินยอม
☐ ไม่ต้องขอความยินยอมใหม่
☐ ขอความยินยอมใหม่ ผู้เข้ารับการวิจัยทุกคน
☐ ขอความยินยอมใหม่เฉพาะ ผู้เข้ารับการวิจัยใหม่และที่อยู่ระหว่างติดตาม

ส่วนที่ 6: สถานการณ์การดำเนินการวิจัย
☐ ยังไม่ได้เริ่มดำเนินการ
☐ เริ่มดำเนินการแล้ว
Enrollment numbers 8 รายการ (เหมือน Renewal)

ส่วนที่ 7: ตารางสรุปการเปลี่ยนแปลง (Change Summary Table) - สำคัญมาก
สำหรับเอกสารแต่ละฉบับ (โครงร่างการวิจัย, เอกสารข้อมูลคำอธิบาย, ใบยินยอม, คู่มือนักวิจัย):

| ลำดับ | หัวข้อ | ข้อความฉบับเดิม | ข้อความฉบับใหม่ | เหตุผล |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |

ส่วนที่ 8: รายชื่อเอกสารที่ขอแก้ไขเพิ่มเติม
โครงร่างการวิจัยฉบับที่......วันที่
เอกสารข้อมูลคำอธิบายสำหรับผู้เข้ารับการวิจัย ฉบับที่......วันที่
ใบยินยอมให้ทำการวิจัยจากผู้เข้ารับการวิจัย ฉบับที่......วันที่
คู่มือนักวิจัย ฉบับที่......วันที่
ประวัติผู้วิจัยและประกาศนียบัตรการฝึกอบรม GCP
.....................................................................................................

## 4.5 Close / Final Report Form - Phase 4

ส่วนที่ 1: บันทึกข้อความ
Cover letter ขอแจ้งปิดโครงการวิจัย

ส่วนที่ 2: ข้อมูลโครงการ (auto-fill)
เหมือน Renewal/Amendment

ส่วนที่ 3: การดำเนินการวิจัย ณ สถานที่วิจัย
1.1 ได้ดำเนินการวิจัยแล้วหรือไม่: ☐ ดำเนินการแล้ว ☐ ไม่ได้ดำเนินการ (ตอบข้อ 1.2 แล้วข้ามไปตอบข้อ 5)
Enrollment numbers 8 รายการ (เหมือน Renewal)

ส่วนที่ 4: เหตุการณ์ไม่พึงประสงค์
เหมือน Renewal (2.1 SAE/SUSAR, 2.2 Unanticipated problems)

ส่วนที่ 5: การดำเนินการวิจัย
เหมือน Renewal (3.1-3.5)

ส่วนที่ 6: หัวข้อการวิจัย
เหมือน Renewal (4.1-4.3)

ส่วนที่ 7: สรุปผลการวิจัยเบื้องต้นตามวัตถุประสงค์ของการวิจัย
Textarea ขนาดใหญ่
หากไม่ได้ดำเนินการวิจัยให้ชี้แจงเหตุผล

---

# 5. COMMANDS REFERENCE

Terminal Setup (3-5 terminals)

| # | Purpose | Command | Notes |
|---|---|---|---|
| 1 | DB | docker compose up -d db | Run once at startup |
| 2 | Backend | docker compose up -d backend | Auto-reload enabled |
| 3 | Frontend | cd frontend && bun run dev | Keep running (auto-reload) |
| 4 | Scripts | cd backend && python -m app.seed_users | For migrations, seeds, tests |
| 5 | Git | cd /home/sa/irb-system && git ... | For commits and pushes |

Docker Commands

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

Backend Commands

    cd /home/sa/irb-system/backend

    # Run backend (dev mode)
    uv run fastapi dev app/main.py

    # Run backend with log แบบ real-time (สำคัญสำหรับ debug 500 errors)
    cd /home/sa/irb-system/backend
    pkill -f "fastapi dev"
    uv run fastapi dev app/main.py 2>&1 | tee /tmp/backend.log

    # ดู log ย้อนหลัง
    tail -50 /tmp/backend.log

    # Migrations
    alembic revision --autogenerate -m "description"
    alembic upgrade head
    alembic downgrade -1

    # Seed data (idempotent - รันซ้ำไม่ error)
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

Frontend Commands

    cd /home/sa/irb-system/frontend

    # Run frontend (dev mode)
    bun run dev

    # Run frontend with clean (สำคัญเมื่อแก้ vite.config หรือเพิ่ม route file ใหม่)
    cd /home/sa/irb-system/frontend
    pkill -f "vite"
    rm -rf node_modules/.vite
    bun run dev

    # Generate API client from openapi.json
    bun run generate-client

    # Production build
    bun run build

Git Commands (Y-Shaped Workflow)

    cd /home/sa/irb-system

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
    git checkout master
    git merge feat/description --no-ff -m "Merge feat: description"
    git push origin master

    # Delete feat branch
    git branch -d feat/description
    git push origin --delete feat/description

    # Verify Y-shape graph
    git log --oneline --graph -8

Alembic Troubleshooting

    # Nuclear reset for repeated failures
    cd /home/sa/irb-system
    docker compose down -v
    docker compose up -d db
    sleep 5
    cd backend
    alembic upgrade head

    # Enum conflicts: use sa.String() in migration, keep StrEnum in models.py

---

# 6. DEVELOPMENT STYLE GUIDE (FastAPI + React Template)

อ้างอิงสไตล์: https://github.com/fastapi/full-stack-fastapi-template

Backend (FastAPI + SQLModel)
- Project Structure: แยกส่วน api/routes/, core/, models.py, crud.py อย่างชัดเจน
- Dependency Injection: ใช้ SessionDep และ CurrentUser จาก app.api.deps เสมอ
- Response Model: ทุก Endpoint ต้องกำหนด response_model เสมอ
- Type Hints: ใช้ Type Hints อย่างเคร่งครัด (Python 3.14+)
- Error Handling: ใช้ HTTPException พร้อม status_code และ detail ที่ชัดเจน
- Transaction Safety: Wrap multi-step writes ด้วย try/except + rollback เพื่อป้องกัน orphan records (รวมถึงลบไฟล์บนดิสก์ที่เขียนไปแล้วด้วย)
- FK Order: สร้าง parent ก่อน child เสมอ (Protocol → Submission → Documents)
- Validation: ตรวจซ้ำที่ backend ด้วย Pydantic field_validator เสมอ ห้ามเชื่อ frontend อย่างเดียว
- File Path: เรียกผ่าน app/core/storage.py เท่านั้น ห้ามต่อ path เองใน route

Frontend (React + TanStack Router)
- File-Based Routing: route.tsx (Layout + Guard), index.tsx (Default Child), $id.tsx (Dynamic Route)
- API Client: ใช้ Client จาก openapi-ts (v0.97+)
    - { body: {...} } สำหรับ POST/PATCH
    - { path: { id } } สำหรับ URL Params
    - { query: { skip, limit } } สำหรับ Query Params
- Data Fetching: ใช้ useQuery, useSuspenseQuery และ useMutation จาก @tanstack/react-query
- Response Handling (Axios 3-Layer):
    const items = Array.isArray(data?.data?.data) ? data.data.data : []
- UI Components: ใช้ shadcn/ui (Radix UI) และ Tailwind CSS
- Auth Guard: ใช้ useEffect ใน Layout Component (ไม่ใช้ beforeLoad)
- Theme-Aware Styling: ใช้ CSS variables (bg-background, text-foreground, bg-card, bg-muted) แทน hardcoded colors
- Dynamic Routes: ใช้ Link to="/path/$paramId" params={{ paramId: id }} ไม่ใช่ string interpolation
- File Upload: ใช้ FormData + fetch() โดยตรง (ไม่ต้อง serialize ผ่าน openapi client)
- Response Body: อ่าน response.text() ครั้งเดียวแล้ว parse JSON เอง (ห้ามเรียก .json() แล้ว .text() ซ้ำ)
- Status Colors: สี badge สถานะต้องมีคู่ dark: เสมอ เช่น
    <Badge className="bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300">APPROVED</Badge>

Git & Workflow
- Y-Shaped Workflow: สร้าง Branch feat/... ทุกครั้ง, Merge ด้วย --no-ff
- Commit Message: ใช้ Conventional Commits (feat:, fix:, docs:)
- Update PROJECT_CONTEXT.md: อัปเดตทุกครั้งที่มีการเปลี่ยนแปลงสำคัญ

AI Coding Rules (สำหรับทุกแชตใหม่)
- ทำตามสไตล์ fastapi/full-stack-fastapi-template
- Backend: SessionDep/CurrentUser, response_model ทุก endpoint, HTTPException, ตรวจ input ซ้ำด้วย Pydantic
- Frontend: useSuspenseQuery + Suspense, shadcn/ui, theme-aware classes เท่านั้น
- ห้าม hardcode สี (bg-white, text-gray-*) โดยไม่มีคู่ dark:
- ทุกไฟล์ที่ AI ส่งให้ต้องมี path เต็ม และส่งทั้งไฟล์ (ไม่ใช่เฉพาะส่วนที่แก้)
- ก่อนเขียนโค้ด ให้ขอดูไฟล์ปัจจุบันที่เกี่ยวข้องก่อนเสมอ
- ห้ามต่อ path ไฟล์เอง ใช้ฟังก์ชันใน app/core/storage.py
- Migration: ใช้ sa.String() สำหรับ enum และตรวจ autogenerate ก่อน apply ทุกครั้ง (Note #8, #26)
- วางแผนก่อนเขียนโค้ดเสมอ (ส่งแผน → อนุมัติ → ค่อยเขียนโค้ด)

---

# 7. CREDENTIALS

All passwords: password123

| Role | Emails |
|---|---|
| Admin | admin@example.com |
| Secretary | secretary@example.com |
| Researchers | researcher1@example.com through researcher6@example.com |
| Reviewers | reviewer1@example.com through reviewer5@example.com |

Researchers (first_name_en / last_name_en seeded แล้วใน seed_users.py):

| # | ชื่อ | แผนก | first_name_en | last_name_en |
|---|---|---|---|---|
| 1 | นางสาวศรีรัตน์ แก้วกัลยา | งานการพยาบาลผู้ป่วยวิสัญญี | Sriratana | Kaewkalaya |
| 2 | ดร.สมชาย ใจดี | ภาควิชาอายุรศาสตร์ | Somchai | Jaidee |
| 3 | รศ.ดร.วิชัย วิชาการ | ภาควิชาศัลยศาสตร์ | Wichai | Wichakan |
| 4 | ผศ.ดร.สมหญิง ผู้ตรวจสอบ | ภาควิชาพยาธิวิทยา | Somying | Phutrucsob |
| 5 | นพ.ทยา รักวิจัย | ภาควิชาเวชศาสตร์ชุมชน | Thaya | Rakwijai |
| 6 | ดร.มานี มีสุข | ภาควิชาเภสัชวิทยา | Manee | Meesuk |

Reviewers:
- ศ.ดร.ประเสริฐ เจริญธรรม (ภาควิชาอายุรศาสตร์) - Prasert Charoentham
- รศ.ดร.วิภา ดีพร้อม (ภาควิชาศัลยศาสตร์) - Wipa Deeprom
- ผศ.ดร.สมศักดิ์ มั่นคง (ภาควิชาพยาธิวิทยา) - Somsak Mankong
- ดร.อรุณ สว่างจิต (ภาควิชาเวชศาสตร์ชุมชน) - Arun Sawangjit
- นพ.ชัยวัฒน์ ปลอดภัย (ภาควิชาเภสัชวิทยา) - Chaiwat Plodpai

---

# 8. PROJECT STATUS

COMPLETED

Phase 1: Foundation (COMPLETE 2026-12-04)
- ลบ Item model + routes (items.py, private.py, utils.py) จาก template
- IRB Domain Models ครบ 16 tables ใน backend/app/models.py:
    user, protocol, protocolsubmission, document,
    reviewassignment, reviewcomment,
    meeting, meetingroom, meetingprotocol, meetingattendance,
    evaluation, secretarysummary, meetingagenda,
    correspondence, irbnumbersequence, auditlog
- Enums เป็น Python StrEnum + sa.String() ใน DB (ไม่ใช้ PostgreSQL enum)
- FK relationships ครบทุกจุด (ReviewAssignment, MeetingProtocol, MeetingAttendance, etc.)
- Alembic migration: be6981d9ae3b_init_irb_models_all_fk
- seed_users.py idempotent (รันซ้ำไม่ error)
- 13 users seeded (1 admin + 1 secretary + 6 researchers + 5 reviewers)
- 5 meeting rooms seeded
- Login API ทำงานครบทุก role (admin, secretary, researcher, reviewer)
- Branding: โลโก้ IRB System (teal shield) + titles + footer
- Git commit สะอาด (master branch)

Phase 2A: Secretary API (COMPLETE 2026-12-14)
- deps.py: เพิ่ม get_current_user_with_role() factory + SecretaryUser/ReviewerUser/ResearcherUser
- secretary.py: สร้างแล้ว (screening-queue, screen, assign, dashboard)
- main.py: register secretary router
- Environment migration: WSL2 Ubuntu-24.04 + Kiri (Docker engine via WSL integration)
- Development Approach: เลือก Approach A (Extend Template) — approved 2026-12-14

IN PROGRESS

Phase 2B: Researcher (CRUD + Team + GCP + Submit)

NEXT STEPS

Step 0: Test Secretary Endpoints (ค้างอยู่ - ทำก่อน Phase 2B)
Build + ทดสอบ 4 endpoints:
- GET /api/v1/secretary/screening-queue
- POST /api/v1/protocols/{id}/screen
- POST /api/v1/protocols/{id}/assign
- GET /api/v1/secretary/dashboard

Phase 2B-core: Researcher CRUD (1-2 days)
- Backend: protocols.py (CRUD + status + save-draft)
- Backend: protocol_team.py (เพิ่ม/ลบสมาชิกทีม)
- Backend: gcp_certificates.py (อัปโหลด/ดูใบรับรอง GCP)
- Migration: เพิ่ม tables protocol_team, user_gcp_certificate + columns
- Frontend: researcher routes (dashboard, list, detail, submit form 6 steps + auto-save)
- Frontend: gcp-certificates management

Phase 2B.1: Upload Path Refactor + English Name Fields (0.5-1 day)
เหตุผล: path เดิมมีภาษาไทย+ชื่อบุคคล → encoding + PDPA

Checklist:
- backend/app/core/storage.py - NEW (path helpers)
- models.py - เพิ่ม first_name_en, last_name_en + field_validator (Latin only)
- models.py - เพิ่ม Document.stored_path + original_filename
- Migration ใหม่ (sa.String, nullable)
- seed_users.py - ใส่ EN names
- settings.tsx - เพิ่มช่อง EN names
- submit.tsx Step 2 - pi_last_name_en (บังคับกรอก)
- POST /protocols/submit - ใช้ storage.py + rollback ลบโฟลเดอร์
- Download endpoint - GET /api/v1/documents/{id}/download
- bun run generate-client

Decisions:
- ทางเลือก B: ให้ผู้ใช้กรอก last_name_en เอง (ไม่ transliterate)
- บังคับกรอกก่อนยื่น (xxx = fallback สุดท้ายเท่านั้น)
- ใช้นามสกุล PI ใน Step 2 (ไม่ใช่ current user)

Phase 2C: Reviewer Dashboard (1-2 days)
- My Assignments list (filter by reviewer_id)
- Evaluation form 44 items (A/B/C/D, JSON storage)
- Public evaluation page (token link, no login)
- Token expiry 30 days + draft auto-save
- Reviewer เห็นเฉพาะโครงการ UNDER_REVIEW

Phase 2D: Admin Dashboard (1 day)
- User management
- System settings (IRB number format, SMTP)
- Audit logs

Phase 3: Email + Certificate (1-2 days)
- Gmail SMTP (500 emails/day free)
- Certificate PDF (dynamic template + QR code)
- Email notifications (submit, assign, decision, renewal reminder)
- GCP certificate expiry notification

Phase 4: Renewal + Amendment + Close (2-3 days)
- Renewal workflow (Continuing Report Form)
- Amendment workflow (Amendment Form + Change Summary Table)
- Close workflow (Final Report Form)
- Shared enrollment numbers component (8 items)
- Protocol status transitions: ACTIVE → RENEWAL_PENDING / AMENDMENT_PENDING / CLOSED

Phase 5: Testing + Deploy (2-3 days)
- Unit tests + E2E tests
- Docker + CI/CD
- Production deployment
- i18n (ไทย/อังกฤษ)
- Security audit

---

# 9. DATABASE SCHEMA

Existing Tables (16 tables - Phase 1)

user - id, email, hashed_password, role (ADMIN/SECRETARY/RESEARCHER/REVIEWER), full_name, degree, major_field, institution, organization, phone, first_name_en, last_name_en, is_active, is_superuser, created_at

protocol - id, title_th, title_en, status, irb_number, sponsor, is_thesis, start_date, end_date, expiry_date, next_follow_up_date, follow_up_status, report_frequency_months (INT: 3/6/12), owner_id (FK→user), last_saved_at, created_at, updated_at

protocolsubmission - id, protocol_id (FK), submission_no, cover_letter (JSON), revision_source, revision_note, submitted_at

document - id, submission_id (FK), document_type (VARCHAR), stored_path, original_filename, version, uploaded_at

reviewassignment - id, reviewer_id (FK→user), protocol_id (FK→protocol), review_type, status, assigned_at

reviewcomment - id, assignment_id (FK→reviewassignment), section, comment_text, is_confidential, created_at

meeting - id, title, scheduled_at, ended_at, room_id (FK→meetingroom), quorum_met, status, created_at

meetingroom - id, name, capacity, location, is_active, created_at

meetingprotocol - id, meeting_id (FK), protocol_id (FK), agenda_order, decision

meetingattendance - id, meeting_id (FK), user_id (FK→user), present, role_in_meeting, checked_in_at

evaluation - id, protocol_id (FK), reviewer_id (FK), eval_token, token_expires_at, decision, scores_json, comments_json, status, created_at, updated_at

secretarysummary - id, protocol_id (FK), meeting_id (FK), summary_text, decision, conditions, created_at

meetingagenda - id, meeting_id (FK), protocol_id (FK, nullable), agenda_order, title, notes

correspondence - id, protocol_id (FK, nullable), letter_type, running_number, subject, body, issued_at

irbnumbersequence - id, year_be, prefix, sequence_counter

auditlog - id, user_id (FK, nullable), action, entity_type, entity_id, details, created_at

Planned Tables (Phase 2B)

protocol_team - id, protocol_id (FK), user_id (FK), role (CO_INVESTIGATOR/COORDINATOR/STATISTICIAN), added_at

user_gcp_certificate - id, user_id (FK), certificate_type (GCP/HUMAN_SUBJECTS/OTHER), stored_path, original_filename, issued_date, expiry_date, uploaded_at

Planned Tables (Phase 4)

protocolrenewal - id, protocol_id (FK), submission_no, report_frequency_months, report_period_start, report_period_end, enrollment_data (JSON), has_sae, has_unanticipated, has_violation, has_deviation, has_pi_change, has_doc_change, has_complaint, has_new_knowledge, has_risk_update, has_news, progress_narrative, requested_extension_months, reason_for_renewal, status, reviewer_comments, new_expiry_date, submitted_at, approved_at, created_at

protocolrenewaldocument - id, renewal_id (FK), document_type, stored_path, original_filename, uploaded_at

protocolamendment - id, protocol_id (FK), amendment_no, changed_categories (JSON), risk_impact, benefit_impact, consent_impact, research_started, enrollment_data (JSON), change_summary (JSON array), narrative, status, approved_at, created_at

protocolamendmentdocument - id, amendment_id (FK), document_type, version, stored_path, original_filename, uploaded_at

protocolclose - id, protocol_id (FK), research_started, enrollment_data (JSON), has_sae, has_unanticipated, has_violation, has_deviation, has_pi_change, has_doc_change, has_complaint, has_new_knowledge, has_risk_update, has_news, final_summary, status, approved_at, created_at

protocolclosedocument - id, close_id (FK), document_type, stored_path, original_filename, uploaded_at

Key Design Decisions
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
- Enrollment numbers (8 items) ใช้ร่วมกันทั้ง Renewal/Amendment/Close → เก็บเป็น JSON ใน field เดียว (ง่ายต่อ query + reuse component)
- Change Summary Table (Amendment) → เก็บเป็น JSON array ใน column เดียว (ไม่ต้อง join table)
- Report frequency → เก็บเป็น INT (3/6/12) ใน protocol.report_frequency_months (คำนวณวันถัดไปง่าย)

---

# 10. CRITICAL TECHNICAL NOTES (Gotchas & Lessons Learned)

1. openapi-ts v0.97 API Signature
OLD (v0.6x): { data: {...} } - DOES NOT WORK
NEW (v0.97): { body: {...} } for POST/PATCH, { path: { id } } for URL params, { query: { skip, limit } } for query

2. Axios 3-Layer Response
API returns: { data: [...], count: N }
Axios wraps: response.data = envelope
Access: const items = Array.isArray(data?.data?.data) ? data.data.data : []

3. SQLModel .count() does not exist
WRONG: session.exec(select(func.count())).count()
CORRECT: all_items = session.exec(select(Model)).all(); count = len(all_items)

4. TanStack Router File Structure
route.tsx = Parent layout + auth guard (has Outlet)
index.tsx = Default child (path: /_layout/admin/)
other.tsx = Child route (path: /_layout/admin/other)
Dynamic param: protocols.$protocolId.tsx → path /_layout/researcher/protocols/$protocolId

5. Git Y-Shaped Workflow
Create feat branch BEFORE committing: git checkout -b feat/feature-name
Merge back with --no-ff: git merge feat/feature-name --no-ff
Delete branch after merge: git branch -d feat/feature-name
Push both feat branch and feature branch

6. Database Cleanup Order (FK Dependencies)
ReviewComment
ReviewAssignment, Document, Certificate, FollowUpReport, SecretarySummary, MeetingProtocol, MeetingAttendance
ProtocolSubmission
Protocol, Meeting, AuditLog, Item
User

7. MeetingRoom API Method Names
roomsReadMeetingRooms() NOT readMeetingRooms
roomsCreateMeetingRoom() NOT createMeetingRoom
roomsUpdateMeetingRoom() NOT updateMeetingRoom
roomsDeleteMeetingRoom() NOT deleteMeetingRoom

8. PostgreSQL Enum Types - CRITICAL LESSON
Problem: SQLAlchemy sa.Enum() tries to CREATE TYPE automatically, causing DuplicateObject errors
Problem: create_type=False parameter doesn't work reliably in all SQLAlchemy versions
Solution: Use sa.String() in migration files for enum columns, keep Python StrEnum in models.py
Why: Application layer validates enum values, DB just stores strings
Impact: Avoids all PostgreSQL enum type conflicts during migration
Applied in migration 800e443d8029 (replaced sa.Enum with sa.String via regex)

9. Alembic Migration Best Practices
Always DROP TABLE IF EXISTS CASCADE before CREATE TABLE in migration upgrade()
DROP TYPE IF EXISTS CASCADE before CREATE TYPE (if using enum types)
When DB state is corrupted: docker compose down -v + docker compose up -d db (nuclear reset)
After reset: alembic upgrade head runs all migrations from scratch
Never manually INSERT into alembic_version table (causes migration chain breaks)

10. Model Relationships - Common Pitfalls
When adding relationship to existing model (e.g., Protocol), ensure it's in the correct class
Protocol class (table=True) vs ProtocolPublic class (no table) - easy to confuse
back_populates must match exactly on both sides
cascade_delete=True automatically deletes child records when parent is deleted

11. seed_users.py - FK Dependency Order
Must delete in strict FK dependency order to avoid violations
Script handles: ReviewComment to ReviewAssignment/Document/etc to ProtocolSubmission to Protocol/Meeting/etc to User
MeetingRooms preserved (master data, no FK to User)

12. FastAPI Router Prefix - Must Not Duplicate
If main.py has prefix="/users", then users.py must NOT have prefix="/users".
If route file has prefix="/secretary", then main.py must NOT have prefix="/secretary".
Solution: Choose one place to define prefix. Recommended: define in route file, and omit in main.py.

13. Vite Port Conflict & Cache
If Vite says "Port 5173 is in use, trying another one...", it will run on 5174.
Browser at localhost:5173 will still use stale code.
Solution: Kill process with pkill -f "vite" or fuser -k 5173/tcp, then restart.
Always clear cache: rm -rf node_modules/.vite before bun run dev.

14. Auth Guard in TanStack Router (useEffect vs beforeLoad)
beforeLoad runs outside React component, so useAuth() (Context) cannot be called there.
Solution: Use useEffect inside the layout component to check auth and redirect using useNavigate.
This ensures the user state is fully loaded before redirecting.

15. Seed Data Script Location
Script must be inside backend/app/ folder to be run as module (python -m app.seed_demo_data).
If placed at backend root, use python seed_demo_data.py instead.

16. Expiring Protocols Date Filter
To display expiring protocols on Frontend, ensure expiry_date is included in ProtocolPublic response model.
Filtering logic: daysLeft = (expiry_date - today).days, display if 0 < daysLeft <= 90.

17. User Profile "Other" Logic
Frontend: If dropdown value == 'Other', show text input bound to field_other.
Submit: Send field = (value == 'Other' ? field_other : value).
Backend: Save final string to DB column. No separate column needed for "Other" flag.

18. Theme-Aware Styling (Dark Mode)
Use CSS variables instead of hardcoded colors:
bg-white -> bg-card
bg-gray-50 -> bg-background (at layout level) or bg-muted/50
text-gray-900 -> text-foreground
text-gray-500 -> text-muted-foreground
border-gray-200 -> border
This ensures automatic theme switching without writing dark: classes everywhere.
Theme controlled by useTheme hook (light/dark/system) stored in localStorage.
ThemeProvider must wrap the entire app in main.tsx.
สีสถานะ (เขียว/เหลือง/แดง) ที่จำเป็นต้องใช้สีตรง ๆ ต้องมีคู่ dark: เสมอ (ดู Development Style Guide ข้อ 11)

19. useSuspenseQuery Pattern (Recommended)
Separate query options into function: getProtocolsQueryOptions()
Use useSuspenseQuery instead of useQuery to avoid isLoading/isError checks
Wrap content with <Suspense fallback={...}>
Matches Full Stack FastAPI Template pattern

20. Vite Proxy for API Requests (CRITICAL)
Problem: Frontend fetch('/api/v1/...') goes to localhost:5173 (Vite) → 404 HTML page
Symptom: "Unexpected end of JSON input" หรือ "Failed to execute 'json' on 'Response'"
Solution: Add proxy in vite.config.ts:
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
After editing vite.config.ts: MUST restart Vite (rm -rf node_modules/.vite && bun run dev)
Do NOT hardcode http://localhost:8000 in frontend fetch (breaks production + CORS)

21. Response Body Stream (Frontend Error Handling)
WRONG: response.json() then response.text() in catch → "body stream already read"
CORRECT: read text once, then parse manually:
    const rawText = await response.text()
    let parsed = null
    try { parsed = JSON.parse(rawText) } catch { /* not JSON */ }
    if (!response.ok) { throw new Error(parsed?.detail || rawText.slice(0,300)) }
    return parsed
This handles both JSON errors and HTML error pages gracefully

22. Field Mapping: Form Fields Not in Model
Problem: Form ส่ง field ที่ไม่มีใน Protocol model (title_en, sponsor, pi_name, sample_size, etc.)
WRONG: Protocol(**all_form_fields) → TypeError / 500
CORRECT: Map field จริงของ model แล้วเก็บส่วนเกินใน JSON:
    protocol = Protocol(title=title_th, abstract=abstract, ...)  # only model fields
    submission = ProtocolSubmission(cover_letter=json.dumps(form_snapshot), ...)
Detail endpoint parses cover_letter JSON → form_data for frontend display

23. FK Constraint Order (Submission before Documents)
Problem: Document.submission_id is NOT NULL → สร้าง Document ก่อน Submission = IntegrityError
WRONG ORDER: Protocol → Documents → Submission
CORRECT ORDER: Protocol → Submission → Documents
Reason: Document.submission_id ต้อง reference existing submission.id

24. IRB Number Duplicate Prevention (CRITICAL)
Problem: InstitutionSetting.sequence_counter ไม่ sync กับข้อมูลจริงใน protocol table
Symptom: "duplicate key value violates unique constraint ix_protocol_irb_number"
Root cause: Seed data สร้าง protocol ด้วย irb_number ตรงๆ โดยไม่ผ่าน counter
Solution: generate_irb_number() ต้อง:
- Query MAX(seq) จาก protocol table ด้วย LIKE pattern 'REC %/69'
- ถ้า counter < max_seq → sync counter = max_seq
- Retry loop: increment → check duplicate → ถ้าซ้ำให้ retry (max 100 ครั้ง)
Code pattern:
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

25. Orphan Protocol Cleanup (Transaction Safety)
Problem: ถ้า endpoint ล้มหลังสร้าง Protocol (เช่น IRB duplicate) → protocol ค้างใน DB
Symptom: Dashboard แสดง DRAFT protocol ที่ไม่มี irb_number, submit ซ้ำไม่ได้
Solution: Wrap endpoint ด้วย try/except + cleanup:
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
Manual cleanup script: ดูใน Backend Commands (Cleanup orphan protocols)
เพิ่มเติม (Phase 2B.1): ต้องลบโฟลเดอร์บนดิสก์ที่เขียนไปแล้วด้วย (shutil.rmtree) ทั้งใน except block และ cleanup script ไม่เช่นนั้นจะเหลือโฟลเดอร์ว่างค้าง (เช่น REC_003-006)

26. Alembic Autogenerate Enum Trap
Problem: alembic revision --autogenerate มัก generate ALTER COLUMN กลับ direction (VARCHAR → Enum)
Symptom: Migration upgrade() พังด้วย "type X does not exist"
Root cause: Alembic detect DB state (VARCHAR) vs model state (Enum) → สร้าง migration ที่เปลี่ยนเป็น Enum
Solution: หลัง autogenerate ต้อง hand-edit migration:
- ลบ op.alter_column ที่เปลี่ยน VARCHAR → Enum ออก
- เพิ่ม op.alter_column ที่เปลี่ยน Enum → VARCHAR (ถ้าต้องการ)
- ใช้ regex script: re.sub(r'type_=sa.Enum([^)]+, name=[^)]+)', 'type_=sa.String()', content)
Best practice: อย่า trust autogenerate สำหรับ enum columns → เขียน migration เอง

27. DocumentType Enum Error (Specific Case)
Problem: "invalid input value for enum documenttype: FULL_PROTOCOL"
Root cause: PostgreSQL enum type 'documenttype' ถูกสร้างจาก migration เก่า (ค่าไม่ครบ)
Solution: Migration dd1789521dba เปลี่ยน document.document_type เป็น VARCHAR + DROP TYPE:
    op.alter_column('document', 'document_type',
        existing_type=sa.Enum(name='documenttype'),
        type_=sa.String(), existing_nullable=False)
    op.execute("DROP TYPE IF EXISTS documenttype CASCADE")

28. TanStack Router Dynamic Link (404 Fix)
WRONG: <Link to={`/path/${id}` as any}> → 404 (route ไม่ match)
CORRECT: <Link to="/path/$paramId" params={{ paramId: id }}> → ใช้ route file protocols.$paramId.tsx
Rule: ต้องสร้างไฟล์ route ให้ตรงกับ to= path ด้วย $paramName ในชื่อไฟล์

29. Multipart Form-Data Authorization
Problem: fetch('/api/...', { body: formData }) ไม่ส่ง Authorization header โดยอัตโนมัติ
Solution: ต้อง set header เอง:
    const token = localStorage.getItem('access_token')
    await fetch('/api/v1/protocols/submit', {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },  // อย่า set Content-Type (browser set boundary เอง)
        body: formDataObj,
    })
Warning: อย่า set 'Content-Type': 'multipart/form-data' เอง → จะพัง boundary

30. Date Format for Form Submission
Python datetime.fromisoformat() ไม่รับ Date object จาก JS
CORRECT: format(date, 'yyyy-MM-dd') ก่อน append → '2026-12-09'
Backend parse: datetime.fromisoformat(value.replace('Z', '+00:00'))
WRONG: date.toISOString() → '2026-12-09T00:00:00.000Z' (บาง parser ไม่รับ)

31. Upload Path Rules (NEW - 2026-12-04)
Problem: path เดิมมีภาษาไทย + ชื่อบุคคล + ชื่อไฟล์ต้นฉบับ → เสี่ยง encoding (Windows/ZIP/URL), PDPA, และชื่อไฟล์ยาวมีอักขระพิเศษ
Solution: path ใช้ A-Z a-z 0-9 . _ - เท่านั้น ชื่อไฟล์ต้นฉบับเก็บใน document.original_filename
- ห้ามคำนวณ path ใหม่ตอนดาวน์โหลด ใช้ document.stored_path เสมอ
- ห้าม serve โฟลเดอร์ uploads ตรง ๆ (ไม่ mount StaticFiles) ต้องผ่าน download endpoint ที่ตรวจสิทธิ์
- ทุกครั้งที่อ่านไฟล์จาก relative path ต้องผ่าน resolve_safe() (กัน path traversal)
- ถ้านักวิจัยแก้นามสกุลภายหลัง: โครงการเดิมไม่เปลี่ยน path โครงการใหม่ใช้นามสกุลใหม่

32. English Name Fields (NEW - 2026-12-04)
last_name_en ใช้สร้าง surname3 ในชื่อโฟลเดอร์ ไม่ใช้ transliteration อัตโนมัติ (ผลไม่คงที่: แก้วกัลยา อาจได้ kae/kaw/kea)
Validation ตรงกันทั้งสองฝั่ง:
- Frontend: รับเฉพาะ A-Z a-z เว้นวรรค - '
- Backend: Pydantic field_validator (ดูโค้ดใน Phase 2B.1 / Document Upload Structure)
- make_surname_code() ใน storage.py ตัดอักขระที่ไม่ใช่ a-z ทิ้ง เป็นด่านที่สอง
- นามสกุลสั้นกว่า 3 ตัว (Li, Wu) ใช้ได้เลย ไม่ต้อง pad
- นามสกุลชนกันได้ ไม่เป็นปัญหา เพราะ REC_seq_yy ไม่ซ้ำอยู่แล้ว suffix มีไว้ให้คนอ่านเท่านั้น
- ผู้ยื่นแทน PI: ใช้ pi_last_name_en จากฟอร์ม Step 2 ไม่ใช่นามสกุลของ current user

33. NoForeignKeysError Between Tables
Problem: SQLAlchemy ไม่เจอ FK ระหว่าง parent/child tables
Root cause: uuid column ใน Base class ไม่มี foreign_key="..."
Solution: ทุก uuid column ที่ชี้ไป table อื่นต้องมี foreign_key="..." ใน Base class (ไม่ใช่แค่ table class)
Affected classes:
- ReviewAssignmentBase: reviewer_id, protocol_id
- MeetingAttendanceBase: meeting_id, user_id
- MeetingProtocolBase: meeting_id, protocol_id
- ReviewCommentBase: assignment_id
- SecretarySummaryBase: protocol_id, meeting_id
- EvaluationBase: protocol_id, reviewer_id
- MeetingAgendaBase: meeting_id, protocol_id
- CorrespondenceBase: protocol_id
- AuditLogBase: user_id

---

# 11. WORKFLOW SUMMARY

Two-Phase Workflow Overview (2026-12-04)
ระบบแบ่งการพิจารณาโครงการออกเป็น 2 ระยะ:
- ระยะที่ 1: Secretary Screening (เลขาตรวจเอกสารเบื้องต้น) - ยังไม่ส่งให้กรรมการ
- ระยะที่ 2: Review → Meeting → Decision (กรรมการอ่าน + ประชุม + ตัดสินใจ)

Flow Diagram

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
     กรรมการอ่านโครงการ + ประเมิน
              ↓
     เลขาสรุปผลประชุม → ตัดสินใจ:
         ├─ อนุมัติ → [APPROVED] → [ACTIVE]
         ├─ แจ้งแก้ไข → [REVISION_REQUIRED] → วนกลับ
         └─ ไม่อนุมัติ → [REJECTED]

Phase 1 Rules: Secretary Screening
- Trigger: Researcher submit สำเร็จ → status = SUBMITTED (IRB number ถูกสร้างอัตโนมัติแล้ว)
- เลขาตรวจ: เอกสารครบตามรายการ 6.1-6.18 หรือไม่ + ข้อมูลในฟอร์มถูกต้องหรือไม่
- ผลการตรวจ:
    - ไม่ครบ/ไม่ถูกต้อง → REVISION_REQUIRED + หมายเหตุจากเลขา (นักวิจัยเห็นหมายเหตุ)
    - ครบถ้วน → UNDER_REVIEW (ส่งให้กรรมการอ่าน)
- Loop: นักวิจัยแก้ไข → RESUBMITTED → กลับเข้าสู่การตรวจของเลขาอีกครั้ง (วนจนกว่าจะครบ)
- กรรมการ (Reviewer) มองไม่เห็นโครงการจนกว่าจะผ่านระยะนี้ (status = UNDER_REVIEW)
- การยื่นแก้ไขแต่ละรอบสร้างโฟลเดอร์ใหม่ (S02_resub, S03_resub, ...) ไม่เขียนทับของเดิม

Phase 2 Rules: Review → Meeting → Decision
- กรรมการอ่านโครงการ + ประเมิน (Evaluation Form 44 ข้อ ผ่าน token link หรือเลขาอัปโหลด PDF แทน)
- เลขา consolidate ความเห็น → ประชุมคณะกรรมการ → เลขาสรุปผลประชุม (SecretarySummary)
- มติที่ประชุม 3 ทาง:
    - อนุมัติ → APPROVED → ACTIVE (ออกใบรับรอง อายุ 1 ปี)
    - แจ้งแก้ไข → REVISION_REQUIRED → นักวิจัยแก้ → RESUBMITTED → วนกลับเข้าสู่ขั้นตอนตามความเหมาะสม
    - ไม่อนุมัติ → REJECTED (จบ)

Status Mapping (Diagram vs Implementation)
- SUBMITTED = เริ่มระยะที่ 1
- SCREENING (ใน enum ปัจจุบัน) = เลขากำลังตรวจเอกสาร (sub-state ของระยะที่ 1)
- PENDING_ASSIGNMENT (ใน enum ปัจจุบัน) = ผ่านการตรวจแล้ว รอเลขามอบหมายกรรมการ/ประเภทการพิจารณา (sub-state ระหว่างระยะที่ 1 → 2)
- UNDER_REVIEW = กรรมการได้รับโครงการแล้ว (เริ่มระยะที่ 2)
- AWAITING_DECISION (ใน enum ปัจจุบัน) = กรรมการประเมินครบ รอประชุม/มติ
- REVISION_REQUIRED = ใช้ร่วมกันทั้งระยะที่ 1 (เอกสารไม่ครบ) และระยะที่ 2 (มติแจ้งแก้ไข) → ต้องแยกแยะจาก revision source
- APPROVED → ACTIVE: ACTIVE คือสถานะโครงการที่อนุมัติและมีใบรับรองใช้งานอยู่

Open Items (ต้องตรวจสอบ/ตัดสินใจก่อนเริ่มทำ Phase 2C)
- ตรวจว่า ProtocolStatus enum ใน models.py มีค่า ACTIVE แล้วหรือยัง (ถ้าไม่มี ต้องเพิ่ม - เก็บเป็น String ไม่ต้องทำ migration enum)
- เพิ่มช่องบันทึกหมายเหตุของเลขา + แหล่งที่มาของ REVISION_REQUIRED (SCREENING vs MEETING) เช่น field revision_source และ revision_note (เก็บใน DB ไม่ใส่ในชื่อโฟลเดอร์)
- Secretary UI: ปุ่ม "ผ่านการตรวจ ส่งให้กรรมการ" และ "ส่งกลับแก้ไข + หมายเหตุ" ในหน้า secretary/protocols.$id.tsx
- Researcher UI: แสดงหมายเหตุจากเลขาในหน้า protocols.$protocolId.tsx และปุ่ม Resubmit (resubmit ต้องสร้างโฟลเดอร์ S{NN}_resub ใหม่)

Protocol Lifecycle (Detailed)
DRAFT → SUBMITTED → SCREENING → PENDING_ASSIGNMENT → UNDER_REVIEW → AWAITING_DECISION → REVISION_REQUIRED → RESUBMITTED → UNDER_REVIEW → AWAITING_DECISION → APPROVED (→ ACTIVE) / REJECTED

(ระยะที่ 1 Screening Loop: SUBMITTED → SCREENING → REVISION_REQUIRED → RESUBMITTED → SCREENING)

Review Workflow
1. Researcher submits protocol + documents (6.1-6.18) → SUBMITTED
2. Phase 1: Secretary checks documents (ไม่ครบ → REVISION_REQUIRED + หมายเหตุ / ครบ → ไปต่อ)
3. Secretary assigns review type (EXPEDITED/FULL_BOARD) + assigns reviewers (active committee) → UNDER_REVIEW
4. Phase 2: Reviewers evaluate (online via token link OR PDF upload by secretary)
5. Secretary consolidates comments then creates summary letter
6. Researcher sees summary (NOT individual evaluations) then revises
7. Researcher resubmits then secretary reviews then sends to reviewers again if needed
8. Secretary summarizes then meeting then decision (APPROVE/REVISE/REJECT)
9. Certificate issued (1-year validity, QR code) → ACTIVE

Renewal Workflow (Phase 4)
1. 60 วันก่อน expiry_date → ระบบส่ง email เตือนนักวิจัย
2. นักวิจัย login → กด "รายงานความก้าวหน้า + ต่ออายุ"
3. กรอกแบบฟอร์ม 6 ส่วน + อัปโหลดเอกสาร
4. Submit → status = SUBMITTED
5. เลขาตรวจเอกสาร (เหมือน Phase 1)
6. กรรมการพิจารณา
7. มติ:
    - อนุมัติต่ออายุ → APPROVED → Protocol.expiry_date += 12 เดือน → ออกใบรับรองใหม่
    - อนุมัติแต่ให้แก้ไข → REVISION_REQUIRED
    - ไม่อนุมัติ → REJECTED → Protocol.status = EXPIRED

Amendment Workflow (Phase 4)
1. โครงการสถานะ ACTIVE → นักวิจัยกด "ขอแก้ไขโครงการ"
2. กรอกแบบฟอร์ม 6 ส่วน + ตารางสรุปการเปลี่ยนแปลง + อัปโหลดเอกสารฉบับแก้ไข
3. Submit → status = SUBMITTED
4. เลขาตรวจเอกสาร (เหมือน Phase 1)
5. กรรมการพิจารณา (โฟกัสที่ "การเปลี่ยนแปลง" และ "ผลกระทบ")
6. มติ:
    - อนุมัติ → APPROVED → อัปเดต Protocol (version, amendment_date) → เก็บเอกสารฉบับใหม่ (ไม่ทับของเดิม)
    - อนุมัติแต่ให้แก้ไข → REVISION_REQUIRED
    - ไม่อนุมัติ → REJECTED → โครงการยังเป็น ACTIVE ฉบับเดิม

Close Workflow (Phase 4)
1. โครงการสถานะ ACTIVE → นักวิจัยกด "ปิดโครงการ"
2. กรอกแบบฟอร์ม 5 ส่วน + สรุปผลการวิจัย + อัปโหลดเอกสาร
3. Submit → status = SUBMITTED
4. เลขาตรวจเอกสาร (เหมือน Phase 1)
5. กรรมการพิจารณา
6. มติ:
    - อนุมัติปิด → APPROVED → Protocol.status = CLOSED
    - ไม่อนุมัติ → REJECTED → โครงการยังเป็น ACTIVE

Document Upload Structure (UPDATED 2026-12-04 - PLANNED, implement in Phase 2B.1)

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

สำหรับ Renewal/Amendment/Close:
    uploads/
      2569/
        REC_001_69_jai/
          R01_renewal/               # ต่ออายุรอบที่ 1
            PROGRESS_REPORT_v1_abc.pdf
          A01_amend/                 # แก้ไขรอบที่ 1
            AMENDED_PROTOCOL_v1_def.pdf
          C01_close/                 # ปิดโครงการ
            FINAL_REPORT_v1_ghi.pdf

กฎ:
- surname3 = นามสกุลอังกฤษ 3 ตัวแรก (a-z พิมพ์เล็ก) จาก pi_last_name_en ในฟอร์ม Step 2, ถ้าว่างใช้ "xxx" (ด่านสุดท้ายเท่านั้น; UI ต้องบังคับกรอกก่อนยื่น)
- S01 = submit (ยื่นครั้งแรก), S02+ = resub (ยื่นแก้ไข) ตัวเลขตรงกับ submission_no
- R01 = renewal รอบที่ 1, A01 = amendment รอบที่ 1, C01 = close รอบที่ 1
- แหล่งที่มาของการแก้ไข (เลขาตีกลับ vs มติที่ประชุม) เก็บใน DB (revision_source) ไม่ใส่ในชื่อโฟลเดอร์
- เก็บ path จริงใน document.stored_path (relative จาก uploads/) ห้ามคำนวณใหม่ตอนดาวน์โหลด
- เก็บชื่อไฟล์ต้นฉบับใน document.original_filename
- ดาวน์โหลดผ่าน endpoint ที่ตรวจสิทธิ์ + resolve_safe() เท่านั้น
- สิทธิ์: นักวิจัยเจ้าของโครงการ, เลขา, กรรมการที่ได้รับมอบหมาย (เฉพาะ status UNDER_REVIEW ขึ้นไป), admin
- โฟลเดอร์เดิม (REC_001-007 พร้อมชื่อไทยและ 01-protocol) เป็นข้อมูลทดสอบ ให้ลบแล้ว seed ใหม่ ไม่ต้อง migrate

storage.py (NEW - backend/app/core/storage.py)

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

Validation สำหรับ English Name (models.py)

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

Secretary Dashboard Features
- Pre-Meeting Tasks: Projects ready for meeting (reviewers completed)
- Follow-up Tracking: Expiring in 2 months (red), Due in 1 month (yellow), Completed (green)
- Statistics: Overall counts (Total, Draft, Submitted, Under Review, Approved, Rejected)
- Meeting Management: Create meeting, add agenda items
- Correspondence: Generate letters with running number สธ. 0315.2 (40.1)/...
- Screening Queue (planned): รายการโครงการสถานะ SUBMITTED/RESUBMITTED รอเลขาตรวจเอกสาร

Researcher Dashboard Features
- Statistics: Total, Draft, Under Review, Approved, Revision Required
- Upcoming Meetings: List of scheduled meetings
- Expiring Protocols: Projects with expiry_date within 90 days
- Profile Settings: Manage Degree, Major Field, Institution, Dept, Org with "Other" options (planned: + ชื่อ/นามสกุลภาษาอังกฤษ)
- Multi-step Submission Form (6 sections) with auto-fill from profile
- Protocol Detail Page: แสดงข้อมูลครบทุก step + เอกสารแนบ + submission info
- Protocol Team Management: เพิ่ม/ลบสมาชิกทีมวิจัย
- GCP Certificate Management: อัปโหลด/ดูใบรับรอง GCP

---

# 12. HOW TO CONTINUE (For AI Chat)

When starting a new chat, read this file and:
- Check current status: Phase 2A COMPLETE, Phase 2B IN PROGRESS
- Read "Two-Phase Workflow Overview" (Phase 1 Secretary Screening, Phase 2 Review → Meeting → Decision) before touching status logic
- Read "Document Upload Structure" and Notes #31-#32 before touching file upload code
- Next immediate task: Step 0 (test secretary endpoints) → Phase 2B-core (Researcher CRUD)
- After Phase 2B-core: Phase 2B.1 (Upload Path Refactor)
- After Phase 2B.1: Phase 2C Reviewer Dashboard
- Create frontend/src/routes/_layout/reviewer/route.tsx (Layout + Auth Guard for REVIEWER role)
- Create frontend/src/routes/_layout/reviewer/index.tsx (My Assignments list - แสดงเฉพาะโครงการ UNDER_REVIEW ที่ assign ให้ reviewer คนนั้น)
- Create frontend/src/routes/reviewer/evaluations.$evalToken.tsx (Public evaluation form, NO auth guard)
- Build 44-item evaluation form (Section A/B/C/D) with JSON storage
- Extend backend/app/api/routes/evaluations.py with token-based GET/POST endpoints
- Implement draft auto-save (localStorage + periodic sync)
- Follow theme-aware classes (bg-background, bg-card, text-foreground)

Key files to create/modify (Step 0 - Test Secretary):
- backend/app/api/deps.py - DONE (role-based dependencies)
- backend/app/api/routes/secretary.py - DONE (4 endpoints)
- backend/app/api/main.py - DONE (register secretary router)
→ Build + test endpoints

Key files to create/modify (Phase 2B-core):
- backend/app/api/routes/protocols.py - NEW (CRUD + status + save-draft)
- backend/app/api/routes/protocol_team.py - NEW (เพิ่ม/ลบสมาชิกทีม)
- backend/app/api/routes/gcp_certificates.py - NEW (อัปโหลด/ดูใบรับรอง GCP)
- backend/app/models.py - EDIT (เพิ่ม protocol_team, user_gcp_certificate, report_frequency_months, last_saved_at)
- backend/alembic/versions/xxxx_add_researcher_tables.py - NEW
- frontend/src/routes/_layout/researcher/route.tsx - NEW (layout + guard)
- frontend/src/routes/_layout/researcher/index.tsx - NEW (dashboard)
- frontend/src/routes/_layout/researcher/protocols.tsx - NEW (list)
- frontend/src/routes/_layout/researcher/protocols.$protocolId.tsx - NEW (detail)
- frontend/src/routes/_layout/researcher/submit.tsx - NEW (6-step form + auto-save)
- frontend/src/routes/_layout/researcher/gcp-certificates.tsx - NEW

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

PROJECT_CONTEXT.md - UPDATE after each phase

Critical reminders:
- Public evaluation page ต้องไม่มี auth guard (ใช้ token เป็น auth)
- Token expiry 30 days → validate token_expires_at ใน backend
- Draft auto-save → PATCH /evaluations/{id} with partial JSON
- Use Suspense + useSuspenseQuery pattern
- Use theme-aware classes (no hardcoded colors; สี badge ต้องมีคู่ dark:)
- Reviewer ต้องไม่เห็นโครงการที่ยังอยู่ในระยะที่ 1 (SUBMITTED/SCREENING/REVISION_REQUIRED จากการตรวจของเลขา)
- ห้ามต่อ path ไฟล์เอง ใช้ storage.py และเก็บ stored_path ใน DB
- ส่งไฟล์ให้ AI ดูก่อนขอให้แก้ และให้ AI ส่งกลับทั้งไฟล์พร้อม path เต็ม
- วางแผนก่อนเขียนโค้ดเสมอ (ส่งแผน → อนุมัติ → ค่อยเขียนโค้ด)

---

# 13. TROUBLESHOOTING GUIDE

Issue: "type already exists" during migration
Solution: Use sa.String() instead of sa.Enum() in migration file, keep StrEnum in models.py

Issue: "relation already exists" during migration
Solution: Add DROP TABLE IF EXISTS CASCADE at start of migration upgrade()

Issue: "column already exists" during migration
Solution: DB state corrupted - do nuclear reset: docker compose down -v && docker compose up -d db

Issue: "Mapper has no property" error
Solution: Check relationship is in correct class (Protocol not ProtocolPublic), verify back_populates matches

Issue: Alembic version tracking broken
Solution: Never manually INSERT into alembic_version. If broken: nuclear reset DB.

Issue: seed_users.py fails with "relation does not exist"
Solution: Migration didn't complete successfully. Check alembic upgrade head output.

Issue: Frontend gets 404 for /api/v1/users/me or /api/v1/secretary/*
Solution: Check if prefix is duplicated in main.py and route file. Also ensure Vite is running on correct port (5173) and cache is cleared.

Issue: "useAuth.getState is not a function"
Solution: useAuth is a React Hook (Context), not a Zustand store. Use useEffect inside the component to check auth, or access localStorage directly.

Issue: Seed script "No module named app.seed_demo_data"
Solution: Ensure the script is inside backend/app/ folder, or run python seed_demo_data.py from backend root.

Issue: Expiry Date not showing on Researcher Dashboard
Solution: Ensure ProtocolPublic in models.py includes expiry_date and next_follow_up_date. Restart Backend and Generate Client.

Issue: User Profile "Other" value not saving
Solution: Check frontend logic: if selected == 'Other', send field_other value as field in payload. Ensure Backend User model accepts long strings for these fields.

Issue: Settings page shows "ฟังก์ชันอัปเดตโปรไฟล์ยังไม่พร้อมใช้งาน"
Solution: Add updateUserMutation to useAuth.tsx using UsersService.updateUserMe({ body: data }). Invalidate currentUser query after success.

Issue: Dark mode not working (white background persists)
Solution: Check Layout routes (researcher/route.tsx, secretary/route.tsx) for hardcoded bg-gray-50. Replace with bg-background. Ensure ThemeProvider wraps app in main.tsx.

Issue: Components still white in dark mode
Solution: Replace hardcoded colors with CSS variables: bg-white -> bg-card, bg-gray-50 -> bg-muted/50, text-gray-900 -> text-foreground, text-gray-500 -> text-muted-foreground.

Issue: Appearance menu stays white in dark mode
Solution: Update dropdown-menu.tsx to use bg-popover/text-popover-foreground (CSS variables) instead of bg-white.

Issue: Status badge อ่านไม่ออกใน dark mode
Solution: เพิ่มคลาสคู่ dark: เช่น bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-300 (ดู Style Guide ข้อ 11)

Issue: "Unexpected end of JSON input" on fetch
Solution: Vite proxy ไม่ถูก set → request ไป localhost:5173 ได้ HTML ไม่ใช่ JSON. Add proxy in vite.config.ts (see Note #20).

Issue: "body stream already read" on Response
Solution: เรียก response.json() แล้ว response.text() ซ้ำ. อ่าน text() ครั้งเดียวแล้ว parse เอง (see Note #21).

Issue: POST /protocols/submit returns 500 "Internal Server Error"
Solution: Check backend log:
    tail -50 /tmp/backend.log
Common causes:
- Field not in model → use JSON in cover_letter (Note #22)
- FK order wrong → Submission before Documents (Note #23)
- IRB duplicate → sync counter + retry (Note #24)
- Enum value invalid → check migration dd1789521dba (Note #27)
- Path/storage error → ตรวจ storage.py, สิทธิ์เขียนโฟลเดอร์ uploads/ (Note #31)

Issue: "duplicate key value violates unique constraint ix_protocol_irb_number"
Solution: sequence_counter ไม่ sync กับข้อมูลจริง. Use generate_irb_number() with sync max + retry (Note #24). Run cleanup script for orphan protocols (Note #25).

Issue: Protocol ค้างใน DB (DRAFT, ไม่มี irb_number)
Solution: Run cleanup script (Backend Commands → Cleanup orphan protocols). Prevent future occurrences with try/except rollback in endpoint.

Issue: โฟลเดอร์ว่างค้างใน uploads/ (เช่น REC_003-006)
Solution: เกิดจาก endpoint ล้มหลังสร้างโฟลเดอร์ หรือ cleanup ลบแค่ DB. ใช้คำสั่ง find ... -empty -delete ใน Backend Commands และใช้ cleanup script เวอร์ชันใหม่ที่ลบโฟลเดอร์ด้วย (Note #25).

Issue: ชื่อโฟลเดอร์ลงท้ายด้วย _xxx
Solution: ผู้ใช้ยังไม่กรอก pi_last_name_en / last_name_en. ตรวจว่า submit.tsx บังคับกรอกก่อนยื่น และ seed_users.py ใส่ค่าให้ผู้ใช้ทดสอบแล้ว (Note #32).

Issue: ดาวน์โหลดไฟล์ไม่เจอหลังผู้ใช้แก้นามสกุล
Solution: ต้องใช้ document.stored_path จาก DB เสมอ ห้ามสร้าง path ใหม่จากโปรไฟล์ปัจจุบัน (Note #31).

Issue: "invalid input value for enum documenttype"
Solution: PostgreSQL enum type จำกัดค่า. Run migration dd1789521dba (change to VARCHAR). See Note #27.

Issue: Alembic autogenerate creates wrong direction (VARCHAR → Enum)
Solution: Hand-edit migration file. Remove op.alter_column that changes to Enum. Use regex script to replace sa.Enum(...) with sa.String(). See Note #26.

Issue: Detail page shows 404 when clicking "ดูรายละเอียด"
Solution: Route file ยังไม่มี. Create protocols.$protocolId.tsx + use Link to="/path/$paramId" params={{ paramId: id }}. Restart Vite to regenerate routeTree. See Note #28.

Issue: Multipart upload 401 Unauthorized
Solution: fetch() with FormData ไม่ส่ง Authorization header อัตโนมัติ. Set headers: { Authorization: Bearer ${token} } เอง. อย่า set Content-Type. See Note #29.

Issue: Date field ส่งแล้ว backend parse ไม่ได้
Solution: JS Date.toISOString() ได้ format ที่บาง parser ไม่รับ. ใช้ format(date, 'yyyy-MM-dd') ก่อน append. Backend: datetime.fromisoformat(value.replace('Z', '+00:00')). See Note #30.

Issue: Vite proxy ไม่ทำงานหลังแก้ vite.config.ts
Solution: ต้อง restart Vite (ไม่ auto-reload config). Run: pkill -f vite && rm -rf node_modules/.vite && bun run dev.

Issue: NoForeignKeysError ระหว่าง migration/seed
Solution: ทุก uuid column ที่ชี้ไป table อื่นต้องมี foreign_key="..." ใน Base class (ไม่ใช่แค่ table class)
- ReviewAssignmentBase: reviewer_id, protocol_id ต้องมี FK
- MeetingAttendanceBase: meeting_id, user_id ต้องมี FK
- MeetingProtocolBase: meeting_id, protocol_id ต้องมี FK
- ReviewCommentBase: assignment_id ต้องมี FK
- SecretarySummaryBase: protocol_id, meeting_id ต้องมี FK
- EvaluationBase: protocol_id, reviewer_id ต้องมี FK

Issue: WSL "Catastrophic failure" / E_UNEXPECTED
Solution: Restart LxssManager service (PowerShell Admin: Restart-Service LxssManager) หรือ reboot เครื่อง. หลัง reboot เปิด Kiri ก่อนแล้วค่อยเข้า WSL.

Issue: Docker CLI "no such file or directory" สำหรับ /var/run/docker.sock
Solution: Kiri WSL integration ต้องเปิดใน Settings → Resources → WSL integration → Ubuntu-24.04 = On. Socket อยู่ที่ /mnt/wsl/kiri/sockets/Ubuntu-24.04/docker.sock.

---

# 14. USER CONTEXT

Name: lbch dev team (Aidan)
Role: Public Health Professional (Senior Level / นักวิชาการสาธารณสุขชำนาญการ)
Affiliation: Regional Cancer Hospital (โรงพยาบาลมะเร็งลพบุรี), Central Thailand
Goal: Senior Professional Level (ชำนาญการพิเศษ) via IRB system research
Tools: Zotero (references), Obsidian (notes), Positron (IDE), Miniconda (env management), VS Code (WSL: Ubuntu-24.04, user: sa), Kiri 0.3.2 (container runtime)
Research Focus: Care models for end-stage cancer patients
Collaboration: Works with nurses, uses SEM/Path Analysis in R
Committee Role: Ethics Committee / Research Committee member, doctoral advisor in epidemiology

---

# 15. REFERENCE DOCUMENTS (local only - gitignored)

- reference/forms/03_submission_form.docx (เดิม: 03แบบยื่นขอรับการพิจารณาจริยธรรมการวิจัย.docx)
- reference/forms/06_subject_info_form.docx (เดิม: 06เอกสารข้อมูลสำหรับผู้ป่วยผู้รับการวิจัย.docx)
- reference/forms/10_new_project_notification.docx (เดิม: 10ขอแจ้งมีโครงการวิจัย.docx)
- reference/forms/01_evaluation_form.pdf (เดิม: 01_แบบประเมิน.pdf)
- reference/forms/02_renewal.pdf (แบบรายงานความก้าวหน้า/ต่ออายุ - Continuing Report Form)
- reference/forms/03_amendment.pdf (แบบแก้ไขเพิ่มเติม - Amendment Form)
- reference/forms/04_close.pdf (แบบปิดโครงการ - Final Report Form)
- reference/certificates/sample_certificate.pdf (เดิม: หนังสือรับรอง.pdf)

ไฟล์ทั้งหมดอยู่ใน .gitignore (local only)
ห้าม commit ขึ้น GitHub เพราะ PDPA + encoding issues
ถ้าต้องแชร์ให้ทีม → ใช้ Obsidian vault หรือ shared drive ของโรงพยาบาลเท่านั้น

---

# 16. PROJECT STRUCTURE

irb-system/
 ├── backend/
 │   ├── app/
 │   │   ├── api/
 │   │   │   ├── routes/
 │   │   │   │   ├── login.py
 │   │   │   │   ├── users.py
 │   │   │   │   ├── secretary.py (Phase 2A - COMPLETE, not yet tested)
 │   │   │   │   ├── protocols.py (PLANNED: Phase 2B-core)
 │   │   │   │   ├── protocol_team.py (PLANNED: Phase 2B-core)
 │   │   │   │   ├── gcp_certificates.py (PLANNED: Phase 2B-core)
 │   │   │   │   └── documents.py (PLANNED: Phase 2B.1)
 │   │   │   ├── deps.py (role-based dependencies)
 │   │   │   └── main.py
 │   │   ├── core/
 │   │   │   ├── config.py
 │   │   │   ├── db.py
 │   │   │   ├── security.py
 │   │   │   └── storage.py (PLANNED: Phase 2B.1)
 │   │   ├── alembic/
 │   │   │   ├── env.py
 │   │   │   └── versions/
 │   │   │       └── be6981d9ae3b_init_irb_models_all_fk.py
 │   │   ├── models.py (16 IRB tables + planned: protocol_team, user_gcp_certificate, protocolrenewal, protocolamendment, protocolclose)
 │   │   ├── crud.py
 │   │   ├── initial_data.py
 │   │   └── seed_users.py (idempotent)
 │   ├── uploads/ (gitignored, .gitkeep tracked)
 │   │   └── {year_BE}/{REC_seq_yy}_{surname3}/S{NN}_{submit|resub}/
 │   └── .env
 ├── frontend/
 │   ├── public/assets/images/
 │   │   ├── fastapi-logo.svg (IRB System branding)
 │   │   ├── fastapi-logo-light.svg
 │   │   ├── fastapi-icon.svg
 │   │   └── fastapi-icon-light.svg
 │   ├── vite.config.ts (+proxy /api → localhost:8000)
 │   ├── tailwind.config.js (darkMode: ["class"])
 │   ├── index.html (title: IRB System)
 │   ├── src/
 │   │   ├── main.tsx (ThemeProvider wrapper)
 │   │   ├── index.css (CSS variables for light/dark)
 │   │   ├── routes/
 │   │   │   ├── _layout/
 │   │   │   │   ├── route.tsx (Main layout with Sidebar)
 │   │   │   │   ├── index.tsx
 │   │   │   │   ├── admin.tsx
 │   │   │   │   ├── settings.tsx
 │   │   │   │   └── researcher/ (PLANNED: Phase 2B)
 │   │   │   │       ├── route.tsx
 │   │   │   │       ├── index.tsx
 │   │   │   │       ├── protocols.tsx
 │   │   │   │       ├── protocols.$protocolId.tsx
 │   │   │   │       ├── submit.tsx
 │   │   │   │       └── gcp-certificates.tsx
 │   │   │   ├── login.tsx
 │   │   │   ├── signup.tsx
 │   │   │   ├── recover-password.tsx
 │   │   │   └── reset-password.tsx
 │   │   ├── components/
 │   │   │   ├── Common/
 │   │   │   │   ├── Logo.tsx
 │   │   │   │   └── Footer.tsx
 │   │   │   └── ui/ (shadcn components, dark-mode aware)
 │   │   ├── hooks/
 │   │   │   └── useAuth.tsx
 │   │   └── client/ (auto-generated by openapi-ts)
 │   └── .env
 ├── reference/ (gitignored - local only)
 │   ├── forms/
 │   ├── certificates/
 │   └── samples/
 ├── PROJECT_CONTEXT.md (this file - update regularly!)
 ├── compose.yml
 ├── compose.override.yml
 └── .env

---

# 17. PHASE TIMELINE

Phase 1: Foundation ✅ COMPLETE (2026-12-04)
- ลบ Item model + routes
- สร้าง 16 IRB domain models
- Alembic migration: be6981d9ae3b
- Seed users (13 users + 5 meeting rooms)
- Branding: IRB System logo + titles + footer

Phase 2A: Secretary API ✅ COMPLETE (2026-12-14)
- deps.py: get_current_user_with_role() factory
- secretary.py: 4 endpoints (screening-queue, screen, assign, dashboard)
- main.py: register secretary router
- Environment migration: WSL2 Ubuntu-24.04 + Kiri

Phase 2B: Researcher CRUD + Team + GCP 🔄 IN PROGRESS (2026-12-14)
Duration: 1-2 สัปดาห์

Step 0: Test Secretary Endpoints (1 day)
- GET /api/v1/secretary/screening-queue
- POST /api/v1/protocols/{id}/screen
- POST /api/v1/protocols/{id}/assign
- GET /api/v1/secretary/dashboard

Phase 2B-core: Researcher CRUD (3-5 days)
- Backend: protocols.py (CRUD + status + save-draft)
- Backend: protocol_team.py (เพิ่ม/ลบสมาชิกทีม)
- Backend: gcp_certificates.py (อัปโหลด/ดูใบรับรอง GCP)
- Migration: เพิ่ม tables protocol_team, user_gcp_certificate
- Frontend: researcher routes (dashboard, list, detail, submit form 6 steps)
- Frontend: gcp-certificates management

Phase 2B.1: Upload Path Refactor + English Name Fields (2-3 days)
- backend/app/core/storage.py (NEW)
- models.py: เพิ่ม first_name_en, last_name_en + validators
- models.py: เพิ่ม Document.stored_path + original_filename
- Migration ใหม่ (sa.String, nullable)
- seed_users.py: ใส่ EN names
- submit.tsx: บังคับกรอก pi_last_name_en ก่อนยื่น

Phase 2C: Reviewer Dashboard 📋 PLANNED
Duration: 1-2 สัปดาห์
- My Assignments list (filter by reviewer_id)
- Evaluation form 44 items (A/B/C/D, JSON storage)
- Public evaluation page (token link, no login)
- Token expiry 30 days + draft auto-save

Phase 2D: Admin Dashboard 📋 PLANNED
Duration: 3-5 วัน
- User management
- System settings (IRB number format, SMTP)
- Audit logs viewer

Phase 3: Email + Certificate 📋 PLANNED
Duration: 1-2 สัปดาห์
- Gmail SMTP (500 emails/day free)
- Certificate PDF (dynamic template + QR code)
- Email notifications (submit, assign, decision, renewal reminder)
- GCP certificate expiry notification

Phase 4: Renewal + Amendment + Close 📋 PLANNED
Duration: 2-3 สัปดาห์
- Renewal workflow (Continuing Report Form)
- Amendment workflow (Amendment Form + Change Summary Table)
- Close workflow (Final Report Form)
- Shared enrollment numbers component (8 items)
- Protocol status transitions

Phase 5: Testing + Deploy + i18n 📋 PLANNED
Duration: 2-3 สัปดาห์
- Unit tests + E2E tests
- Docker + CI/CD
- Production deployment
- i18n (ไทย/อังกฤษ)
- Security audit

Total Estimated Duration: 10-14 สัปดาห์ (2.5-3.5 เดือน)

---

# 18. RISK REGISTER

| # | Risk | Impact | Probability | Mitigation |
|---|------|--------|-------------|------------|
| 1 | Technical debt จาก template code ที่ไม่ใช้ | Medium | High | ลบ Item model + UI ที่ไม่ใช้ทันที (ทำแล้วใน Phase 1) |
| 2 | Migration conflicts จาก enum types | High | Medium | ใช้ sa.String() แทน sa.Enum() ใน migration (Note #8, #26) |
| 3 | File upload security (path traversal) | Critical | Low | ใช้ resolve_safe() + ตรวจสอบสิทธิ์ (Note #31) |
| 4 | IRB number duplicate | High | Medium | generate_irb_number() with sync max + retry (Note #24) |
| 5 | Orphan protocols (DRAFT without irb_number) | Medium | Medium | try/except rollback + cleanup script (Note #25) |
| 6 | PDPA violation จากชื่อไฟล์ภาษาไทย | Critical | Low | ใช้อักษรอังกฤษล้วน + stored_path ใน DB (Note #31, #32) |
| 7 | Vite proxy ไม่ทำงาน | Medium | Medium | ตั้งค่า proxy ใน vite.config.ts + restart Vite (Note #20) |
| 8 | Frontend 404 จาก route structure | Medium | Medium | ใช้ TanStack Router file-based routing + Link params (Note #28) |
| 9 | Database corruption จาก migration failures | High | Low | Nuclear reset: docker compose down -v + alembic upgrade head |
| 10 | Token expiry สำหรับ public evaluation | Medium | Low | Validate token_expires_at ใน backend + 30-day expiry |
| 11 | WSL service crash (E_UNEXPECTED) | Medium | Medium | Restart LxssManager หรือ reboot เครื่อง |
| 12 | Kiri TCP connection timeout | Low | Medium | ใช้ WSL integration socket แทน TCP (Settings → Resources → WSL integration → Ubuntu-24.04 = On) |

---

END OF CONTEXT