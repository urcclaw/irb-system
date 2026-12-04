#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

echo "=== Phase 0 Setup: Clean Start ==="

# 1) สร้าง reference structure (ASCII only)
mkdir -p reference/forms reference/certificates reference/samples backend/uploads
touch reference/.gitkeep backend/uploads/.gitkeep

# 2) ย้ายไฟล์จาก IRB-system/ ด้วย glob ASCII (ไม่ต้องพิมพ์ไทย)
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
  
  # pdf ที่เหลือ (ชื่อไทยล้วน เช่น kนิศากร.pdf, หนังสือรับรอง.pdf)
  for f in IRB-system/*.pdf; do
    [ -f "$f" ] && mv "$f" reference/certificates/sample_letter.pdf
  done
  
  # PROJECT_CONTEXT.md → ย้ายไป root
  [ -f "IRB-system/PROJECT_CONTEXT.md" ] && mv IRB-system/PROJECT_CONTEXT.md ./PROJECT_CONTEXT.md
  
  # ลบโฟลเดอร์ IRB-system/ ที่ว่างแล้ว
  rm -rf IRB-system
  echo "   Done: IRB-system/ removed"
fi

# 3) เขียน .gitignore ใหม่ (heredoc single-quote = ปลอดภัย)
cat > .gitignore <<'GITIGNORE'
# reference docs: ignore contents, keep folder via .gitkeep
reference/*
!reference/.gitkeep

# user uploads (PDPA-sensitive, never commit)
backend/uploads/*
!backend/uploads/.gitkeep

# env & secrets
.env
.env.*
!.env.example
backend/.env
frontend/.env

# python
__pycache__/
*.py[cod]
.venv/
venv/

# node/bun
node_modules/
dist/
.vite/
*.local

# ide/os
.vscode/
.idea/
.DS_Store
Thumbs.db

# logs
*.log
GITIGNORE
echo "-> .gitignore updated"

# 4) Stage เฉพาะไฟล์ที่ถูกต้อง
git add .gitignore reference/.gitkeep backend/uploads/.gitkeep PROJECT_CONTEXT.md 2>/dev/null || true

echo ""
echo "=== STAGED FILES (must be 4 files max) ==="
git diff --cached --name-only

echo ""
echo "=== TRACKED docx/pdf (must be empty) ==="
git ls-files | grep -E '\.(docx|pdf)$' || echo "(clean)"

echo ""
echo "=== NEXT STEP ==="
echo "If STAGED shows only .gitignore, .gitkeep files, PROJECT_CONTEXT.md:"
echo "  git commit -m 'chore: phase0 clean start (gitignore + reference structure)'"
echo ""
echo "If STAGED shows .pdf/.docx -> STOP, do NOT commit, tell me"
