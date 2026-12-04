#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

echo "=== 1) Commit branding ==="
git add -A
git commit -m "feat: replace FastAPI branding with IRB System (logo, titles, footer)" || echo "(nothing)"

echo "=== 2) ยืนยัน login ครบ 4 roles (curl) ==="
for U in admin@example.com secretary@example.com researcher1@example.com reviewer1@example.com; do
  R=$(curl -s -X POST http://localhost:8000/api/v1/login/access-token \
      -H "Content-Type: application/x-www-form-urlencoded" \
      -d "username=$U&password=password123")
  if echo "$R" | grep -q "access_token"; then
    echo "  OK   $U"
  else
    echo "  FAIL $U -> $R"
  fi
done

echo "=== 3) ยืนยัน /users/me ได้ role ถูก ==="
T=$(curl -s -X POST http://localhost:8000/api/v1/login/access-token \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=secretary@example.com&password=password123" \
    | python3 -c "import sys,json;print(json.load(sys.stdin)['access_token'])")
curl -s http://localhost:8000/api/v1/users/me -H "Authorization: Bearer $T" \
    | python3 -c "import sys,json;d=json.load(sys.stdin);print('  role=',d['role'],'name=',d['full_name'])"

echo ""
echo "=== PHASE 1 CLOSED ==="
echo "เปิด http://localhost:8000/login แล้วลอง login ด้วย:"
echo "  secretary@example.com / password123"
echo "  researcher1@example.com / password123"
