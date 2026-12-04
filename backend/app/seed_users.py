import uuid
from sqlmodel import Session, select
from app.core.db import engine
from app.models import User, UserRole, MeetingRoom
from app.core.security import get_password_hash

RESEARCHERS = [
    {"email": "researcher1@example.com", "full_name": "นางสาวศรีรัตน์ แก้วกัลยา", "first_name_en": "Sriratana", "last_name_en": "Kaewkalaya", "institution": "งานการพยาบาลผู้ป่วยวิสัญญี"},
    {"email": "researcher2@example.com", "full_name": "ดร.สมชาย ใจดี", "first_name_en": "Somchai", "last_name_en": "Jaidee", "institution": "ภาควิชาอายุรศาสตร์"},
    {"email": "researcher3@example.com", "full_name": "รศ.ดร.วิชัย วิชาการ", "first_name_en": "Wichai", "last_name_en": "Wichakan", "institution": "ภาควิชาศัลยศาสตร์"},
    {"email": "researcher4@example.com", "full_name": "ผศ.ดร.สมหญิง ผู้ตรวจสอบ", "first_name_en": "Somying", "last_name_en": "Phutrucsob", "institution": "ภาควิชาพยาธิวิทยา"},
    {"email": "researcher5@example.com", "full_name": "นพ.ทยา รักวิจัย", "first_name_en": "Thaya", "last_name_en": "Rakwijai", "institution": "ภาควิชาเวชศาสตร์ชุมชน"},
    {"email": "researcher6@example.com", "full_name": "ดร.มานี มีสุข", "first_name_en": "Manee", "last_name_en": "Meesuk", "institution": "ภาควิชาเภสัชวิทยา"},
]

REVIEWERS = [
    {"email": "reviewer1@example.com", "full_name": "ศ.ดร.ประเสริฐ เจริญธรรม", "first_name_en": "Prasert", "last_name_en": "Charoentham", "institution": "ภาควิชาอายุรศาสตร์"},
    {"email": "reviewer2@example.com", "full_name": "รศ.ดร.วิภา ดีพร้อม", "first_name_en": "Wipa", "last_name_en": "Deeprom", "institution": "ภาควิชาศัลยศาสตร์"},
    {"email": "reviewer3@example.com", "full_name": "ผศ.ดร.สมศักดิ์ มั่นคง", "first_name_en": "Somsak", "last_name_en": "Mankong", "institution": "ภาควิชาพยาธิวิทยา"},
    {"email": "reviewer4@example.com", "full_name": "ดร.อรุณ สว่างจิต", "first_name_en": "Arun", "last_name_en": "Sawangjit", "institution": "ภาควิชาเวชศาสตร์ชุมชน"},
    {"email": "reviewer5@example.com", "full_name": "นพ.ชัยวัฒน์ ปลอดภัย", "first_name_en": "Chaiwat", "last_name_en": "Plodpai", "institution": "ภาควิชาเภสัชวิทยา"},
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
        created = 0
        for r in RESEARCHERS:
            existing = session.exec(select(User).where(User.email == r["email"])).first()
            if not existing:
                session.add(User(
                    email=r["email"],
                    hashed_password=get_password_hash("password123"),
                    full_name=r["full_name"],
                    role=UserRole.RESEARCHER,
                    first_name_en=r["first_name_en"],
                    last_name_en=r["last_name_en"],
                    institution=r["institution"],
                ))
                created += 1
        for r in REVIEWERS:
            existing = session.exec(select(User).where(User.email == r["email"])).first()
            if not existing:
                session.add(User(
                    email=r["email"],
                    hashed_password=get_password_hash("password123"),
                    full_name=r["full_name"],
                    role=UserRole.REVIEWER,
                    first_name_en=r["first_name_en"],
                    last_name_en=r["last_name_en"],
                    institution=r["institution"],
                ))
                created += 1
        sec = session.exec(select(User).where(User.email == "secretary@example.com")).first()
        if not sec:
            session.add(User(
                email="secretary@example.com",
                hashed_password=get_password_hash("password123"),
                full_name="เลขา IRB",
                role=UserRole.SECRETARY,
                first_name_en="Secretary",
                last_name_en="IRB",
            ))
            created += 1
        session.commit()
        print(f"Created {created} new users (skipped existing)")

def seed_meeting_rooms():
    with Session(engine) as session:
        created = 0
        for room in MEETING_ROOMS:
            existing = session.exec(select(MeetingRoom).where(MeetingRoom.name == room["name"])).first()
            if not existing:
                session.add(MeetingRoom(**room))
                created += 1
        session.commit()
        print(f"Created {created} new meeting rooms (skipped existing)")

if __name__ == "__main__":
    seed_users()
    seed_meeting_rooms()
