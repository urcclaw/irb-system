#!/usr/bin/env bash
set -uo pipefail
cd "$(dirname "$0")"

echo "=== 1) ไฟล์ login.tsx (ทั้งไฟล์) ==="
find frontend/src -name "login.tsx" -exec cat {} \; 2>/dev/null || echo "(no login.tsx)"

echo ""
echo "=== 2) logo / fastapi assets (ไม่รวม node_modules) ==="
find frontend -type f \( -iname "*logo*" -o -iname "*fastapi*" \) 2>/dev/null | grep -v node_modules | head -20

echo ""
echo "=== 3) ข้อความ branding ที่ต้องเปลี่ยน ==="
grep -rn "FastAPI\|Full Stack\|fastapi-logo" frontend/src --include="*.tsx" --include="*.ts" 2>/dev/null | head -20

echo ""
echo "=== 4) index.html (title/browser tab) ==="
grep -n "<title>" frontend/index.html 2>/dev/null
