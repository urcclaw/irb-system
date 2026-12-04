#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

echo "=== 1) สร้าง IRB logo SVG (ทับ fastapi เดิม) ==="

# Dark mode logo (พื้นใส ตัวหนังสือขาว/teal)
cat > frontend/public/assets/images/fastapi-logo.svg <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 50" fill="none">
  <path d="M25 5 L40 12 L40 28 C40 38 33 45 25 48 C17 45 10 38 10 28 L10 12 Z" fill="#0d9488" stroke="#0d9488" stroke-width="2"/>
  <text x="25" y="32" text-anchor="middle" font-family="system-ui, sans-serif" font-weight="700" font-size="14" fill="white">IRB</text>
  <text x="55" y="33" font-family="system-ui, sans-serif" font-weight="600" font-size="22" fill="#0d9488">IRB System</text>
</svg>
SVG

# Light mode logo (ตัวหนังสือเข้ม)
cat > frontend/public/assets/images/fastapi-logo-light.svg <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 50" fill="none">
  <path d="M25 5 L40 12 L40 28 C40 38 33 45 25 48 C17 45 10 38 10 28 L10 12 Z" fill="#0f766e" stroke="#0f766e" stroke-width="2"/>
  <text x="25" y="32" text-anchor="middle" font-family="system-ui, sans-serif" font-weight="700" font-size="14" fill="white">IRB</text>
  <text x="55" y="33" font-family="system-ui, sans-serif" font-weight="600" font-size="22" fill="#0f766e">IRB System</text>
</svg>
SVG

# Icon only (dark)
cat > frontend/public/assets/images/fastapi-icon.svg <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 50 50" fill="none">
  <path d="M25 3 L43 11 L43 29 C43 40 35 47 25 49 C15 47 7 40 7 29 L7 11 Z" fill="#0d9488" stroke="#0d9488" stroke-width="2"/>
  <text x="25" y="32" text-anchor="middle" font-family="system-ui, sans-serif" font-weight="700" font-size="14" fill="white">IRB</text>
</svg>
SVG

# Icon only (light)
cat > frontend/public/assets/images/fastapi-icon-light.svg <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 50 50" fill="none">
  <path d="M25 3 L43 11 L43 29 C43 40 35 47 25 49 C15 47 7 40 7 29 L7 11 Z" fill="#0f766e" stroke="#0f766e" stroke-width="2"/>
  <text x="25" y="32" text-anchor="middle" font-family="system-ui, sans-serif" font-weight="700" font-size="14" fill="white">IRB</text>
</svg>
SVG

echo "   Created 4 SVG files"

echo "=== 2) แก้ Logo.tsx (เปลี่ยน alt) ==="
sed -i 's/alt="FastAPI"/alt="IRB System"/g' frontend/src/components/Common/Logo.tsx
echo "   Logo.tsx alt text updated"

echo "=== 3) แก้ page titles ในทุก route ==="
find frontend/src/routes -name "*.tsx" -exec sed -i 's/FastAPI Template/IRB System/g' {} \;
echo "   Route titles updated"

echo "=== 4) แก้ Footer.tsx ==="
sed -i 's/Full Stack FastAPI Template/IRB System/g' frontend/src/components/Common/Footer.tsx
echo "   Footer updated"

echo "=== 5) แก้ index.html title ==="
sed -i 's/<title>Full Stack FastAPI Project<\/title>/<title>IRB System<\/title>/' frontend/index.html
echo "   index.html title updated"

echo "=== 6) ตรวจสิ่งที่เปลี่ยน ==="
echo "-- Logo.tsx alt --"
grep 'alt=' frontend/src/components/Common/Logo.tsx
echo "-- Route titles --"
grep -h "title:" frontend/src/routes/login.tsx frontend/src/routes/_layout/index.tsx | head -4
echo "-- Footer --"
grep "IRB System" frontend/src/components/Common/Footer.tsx
echo "-- index.html --"
grep "<title>" frontend/index.html

echo "=== 7) Rebuild backend (frontend ถูก build เข้า image) ==="
docker compose build backend
docker compose up -d backend
sleep 8

echo ""
echo "=== BRANDING UPDATE COMPLETE ==="
echo "Refresh browser: http://localhost:8000/login"
