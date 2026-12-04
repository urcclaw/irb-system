#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

echo "=== Fixing missing foreign_key= in models.py ==="

# Fix 1: ReviewAssignmentBase - reviewer_id needs FK
python3 -c "
import re
with open('backend/app/models.py') as f: s = f.read()
s = s.replace(
    'reviewer_id: uuid.UUID\n    protocol_id: uuid.UUID\n    review_type:',
    'reviewer_id: uuid.UUID = Field(foreign_key=\"user.id\")\n    protocol_id: uuid.UUID = Field(foreign_key=\"protocol.id\")\n    review_type:'
)
with open('backend/app/models.py','w') as f: f.write(s)
print('Fixed ReviewAssignmentBase')
"

# Fix 2: MeetingAttendanceBase - user_id needs FK
python3 -c "
with open('backend/app/models.py') as f: s = f.read()
s = s.replace(
    'meeting_id: uuid.UUID\n    user_id: uuid.UUID\n    present:',
    'meeting_id: uuid.UUID = Field(foreign_key=\"meeting.id\")\n    user_id: uuid.UUID = Field(foreign_key=\"user.id\")\n    present:'
)
with open('backend/app/models.py','w') as f: f.write(s)
print('Fixed MeetingAttendanceBase')
"

# Verify
echo "== Verify FK fixes =="
grep -n 'foreign_key=' backend/app/models.py | grep -E '(reviewer_id|user_id|protocol_id)'

echo "== Build + restart =="
docker compose build backend
docker compose up -d db backend
sleep 10

echo "== Nuclear reset DB + re-migrate =="
docker compose down -v
docker compose up -d db
sleep 5
docker compose up -d backend
sleep 10

echo "== Delete old migrations + recreate =="
docker compose exec backend bash -c "rm -f /app/backend/app/alembic/versions/*.py"
docker compose exec backend alembic revision --autogenerate -m "init irb models with FK"
docker compose exec backend alembic upgrade head

echo "== Seed superuser =="
docker compose exec backend python -m app.initial_data

echo "== Tables =="
docker compose exec db psql -U postgres -d app -c "\dt"
