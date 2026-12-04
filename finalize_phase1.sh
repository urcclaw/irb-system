#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

echo "=== 1) Commit ทุกอย่าง ==="
git add -A
git status --short
git commit -m "feat: phase1 foundation (IRB models, remove Item, FK fixes)" || echo "(nothing to commit)"

echo "=== 2) สร้าง seed_users.py ==="
cat > backend/app/seed_users.py <<'SEED'
import uuid
from sqlmodel import Session
from app.core.db import engine, init_db
from app.models import User, UserRole, MeetingRoom
from app.core.security import get_password_hash

RESEARCHERS = [
    {"email": "researcher1@example.com", "full_name": "นางสาวศรีรัตน์ แก้วกัลยา", "first_name_en": "Sriratana", "last_name_en": "Kaewkalaya", "department": "งานการพยาบาลผู้ป่วยวิสัญญี"},
    {"email": "researcher2@example.com", "full_name": "ดร.สมชาย ใจดี", "first_name_en": "Somchai", "last_name_en": "Jaidee", "department": "ภาควิชาอายุรศาสตร์"},
    {"email": "researcher3@example.com", "full_name": "รศ.ดร.วิชัย วิชาการ", "first_name_en": "Wichai", "last_name_en": "Wichakan", "department": "ภาควิชาศัลยศาสตร์"},
    {"email": "researcher4@example.com", "full_name": "ผศ.ดร.สมหญิง ผู้ตรวจสอบ", "first_name_en": "Somying", "last_name_en": "Phutrucsob", "department": "ภาควิชาพยาธิวิทยา"},
    {"email": "researcher5@example.com", "full_name": "นพ.ทยา รักวิจัย", "first_name_en": "Thaya", "last_name_en": "Rakwijai", "department": "ภาควิชาเวชศาสตร์ชุมชน"},
    {"email": "researcher6@example.com", "full_name": "ดร.มานี มีสุข", "first_name_en": "Manee", "last_name_en": "Meesuk", "department": "ภาควิชาเภสัชวิทยา"},
]

REVIEWERS = [
    {"email": "reviewer1@example.com", "full_name": "ศ.ดร.ประเสริฐ เจริญธรรม", "first_name_en": "Prasert", "last_name_en": "Charoentham", "department": "ภาควิชาอายุรศาสตร์"},
    {"email": "reviewer2@example.com", "full_name": "รศ.ดร.วิภา ดีพร้อม", "first_name_en": "Wipa", "last_name_en": "Deeprom", "department": "ภาควิชาศัลยศาสตร์"},
    {"email": "reviewer3@example.com", "full_name": "ผศ.ดร.สมศักดิ์ มั่นคง", "first_name_en": "Somsak", "last_name_en": "Mankong", "department": "ภาควิชาพยาธิวิทยา"},
    {"email": "reviewer4@example.com", "full_name": "ดร.อรุณ สว่างจิต", "first_name_en": "Arun", "last_name_en": "Sawangjit", "department": "ภาควิชาเวชศาสตร์ชุมชน"},
    {"email": "reviewer5@example.com", "full_name": "นพ.ชัยวัฒน์ ปลอดภัย", "first_name_en": "Chaiwat", "last_name_en": "Plodpai", "department": "ภาควิชาเภสัชวิทยา"},
]

MEETING_ROOMS = [
    {"name": "ห้องประชุม IRB 1", "capacity": 20, "location": "ชั้น 3 อาคารวิจัย"},
    {"name": "ห้องประชุม IRB 2", "capacity": 30, "location": "ชั้น 4 อาคารวิจัย"},
    {"name": "ห้องประชุมใหญ่", "capacity": 50, "location": "ชั้น 2 อาคารหลัก"},
    {"name": "ห้องประชุมเล็ก", "capacity": 10, "location": "ชั้น 3 อาคารวิจัย"},
    {"name": "ห้องประชุมออนไลน์", "capacity": 100, "location": "Virtual"},
]

def seed_users():
    with Session(engine) as session:
        # Researchers
        for r in RESEARCHERS:
            user = User(
                email=r["email"],
                hashed_password=get_password_hash("password123"),
                full_name=r["full_name"],
                role=UserRole.RESEARCHER,
                first_name_en=r["first_name_en"],
                last_name_en=r["last_name_en"],
                institution=r["department"],
            )
            session.add(user)
        
        # Reviewers
        for r in REVIEWERS:
            user = User(
                email=r["email"],
                hashed_password=get_password_hash("password123"),
                full_name=r["full_name"],
                role=UserRole.REVIEWER,
                first_name_en=r["first_name_en"],
                last_name_en=r["last_name_en"],
                institution=r["department"],
            )
            session.add(user)
        
        # Secretary
        secretary = User(
            email="secretary@example.com",
            hashed_password=get_password_hash("password123"),
            full_name="เลขา IRB",
            role=UserRole.SECRETARY,
            first_name_en="Secretary",
            last_name_en="IRB",
        )
        session.add(secretary)
        
        session.commit()
        print(f"Seeded {len(RESEARCHERS)} researchers, {len(REVIEWERS)} reviewers, 1 secretary")

def seed_meeting_rooms():
    with Session(engine) as session:
        for room in MEETING_ROOMS:
            mr = MeetingRoom(**room)
            session.add(mr)
        session.commit()
        print(f"Seeded {len(MEETING_ROOMS)} meeting rooms")

if __name__ == "__main__":
    seed_users()
    seed_meeting_rooms()
SEED

echo "=== 3) Seed ข้อมูล ==="
docker compose exec backend python -m app.seed_users

echo "=== 4) ทดสอบ API ==="
# Login
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/login/access-token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@example.com&password=changethis" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

echo "Token: ${TOKEN:0:20}..."

# ดู users
curl -s http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer $TOKEN" | python3 -m json.tool | head -20

echo "=== 5) รัน frontend (ถ้ามีใน compose) ==="
docker compose up -d frontend 2>/dev/null || echo "(frontend not in compose - run manually)"

echo ""
echo "=== PHASE 1 COMPLETE ==="
echo "Backend: http://localhost:8000/docs"
echo "Frontend: http://localhost:5173 (ถ้ารัน manual)"
echo "Mailpit: http://localhost:8025"
echo ""
echo "Users:"
echo "  Admin: admin@example.com / changethis"
echo "  Secretary: secretary@example.com / password123"
echo "  Researchers: researcher1-6@example.com / password123"
echo "  Reviewers: reviewer1-5@example.com / password123"
