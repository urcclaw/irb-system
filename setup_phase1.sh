#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

echo "=== Phase 1 Setup: Reference Docs + Remove Item ==="

# ============================================
# PART 1: Reference Docs Structure
# ============================================
echo ""
echo "--- Part 1: Moving reference docs ---"

mkdir -p reference/forms reference/certificates reference/samples backend/uploads
touch reference/.gitkeep backend/uploads/.gitkeep

if [ -d "IRB-system" ]; then
  echo "-> Moving files from IRB-system/ to reference/"
  
  # docx ขึ้นต้นด้วยเลข
  for f in IRB-system/03*.docx; do
    [ -f "$f" ] && mv "$f" reference/forms/03_submission_form.docx
  done
  for f in IRB-system/06*.docx; do
    [ -f "$f" ] && mv "$f" reference/forms/06_subject_info_form.docx
  done
  for f in IRB-system/10*.docx; do
    [ -f "$f" ] && mv "$f" reference/forms/10_new_project_notification.docx
  done
  
  # pdf ขึ้นต้น ASCII
  for f in IRB-system/01_*.pdf; do
    [ -f "$f" ] && mv "$f" reference/forms/01_evaluation_form.pdf
  done
  for f in IRB-system/CCI_*.pdf; do
    [ -f "$f" ] && mv "$f" reference/samples/CCI_000443_sample.pdf
  done
  
  # pdf ที่เหลือ (ชื่อไทยล้วน)
  for f in IRB-system/*.pdf; do
    [ -f "$f" ] && mv "$f" reference/certificates/sample_letter.pdf
  done
  
  # PROJECT_CONTEXT.md → root
  [ -f "IRB-system/PROJECT_CONTEXT.md" ] && mv IRB-system/PROJECT_CONTEXT.md ./PROJECT_CONTEXT.md
  
  # ลบโฟลเดอร์ IRB-system/
  rm -rf IRB-system
  echo "   Done: IRB-system/ removed"
else
  echo "   IRB-system/ not found (already moved?)"
fi

# ============================================
# PART 2: Remove Item (1A - Clean Start)
# ============================================
echo ""
echo "--- Part 2: Removing Item model + routes ---"

# Backend: ลบ routes/items.py
if [ -f "backend/app/api/routes/items.py" ]; then
  rm backend/app/api/routes/items.py
  echo "   Removed: backend/app/api/routes/items.py"
fi

# Backend: ลบ routes/private.py (internal tools)
if [ -f "backend/app/api/routes/private.py" ]; then
  rm backend/app/api/routes/private.py
  echo "   Removed: backend/app/api/routes/private.py"
fi

# Backend: ลบ routes/utils.py (password recovery - ยังไม่จำเป็น)
if [ -f "backend/app/api/routes/utils.py" ]; then
  rm backend/app/api/routes/utils.py
  echo "   Removed: backend/app/api/routes/utils.py"
fi

# Frontend: ลบ items routes (ถ้ามี)
if [ -f "frontend/src/routes/_layout/items.tsx" ]; then
  rm frontend/src/routes/_layout/items.tsx
  echo "   Removed: frontend/src/routes/_layout/items.tsx"
fi

# Frontend: ลบ items components (ถ้ามี)
if [ -d "frontend/src/components/Items" ]; then
  rm -rf frontend/src/components/Items
  echo "   Removed: frontend/src/components/Items/"
fi

# Tests: ลบ items tests (ถ้ามี)
if [ -f "backend/tests/api/routes/test_items.py" ]; then
  rm backend/tests/api/routes/test_items.py
  echo "   Removed: backend/tests/api/routes/test_items.py"
fi

# ============================================
# PART 3: Stage + Check
# ============================================
echo ""
echo "=== STAGED FILES ==="
git add -A
git status --short

echo ""
echo "=== TRACKED docx/pdf (must be empty) ==="
git ls-files | grep -E '\.(docx|pdf)$' || echo "(clean)"

echo ""
echo "=== NEXT STEP ==="
echo "If TRACKED shows (clean) and STAGED looks good:"
echo "  git commit -m 'feat: phase1 foundation (remove Item, add reference structure)'"
echo ""
echo "Then tell me to send backend/app/models.py (IRB version, no Item)"
