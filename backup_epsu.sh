#!/usr/bin/env bash
set -euo pipefail

cd /workspaces/EPSU_clear

echo "=== 1. Exporting database snapshot (outside repo push) ==="
mkdir -p /tmp/epsu_backup
STAMP="$(date +%Y%m%d_%H%M%S)"
if [ -f db.sqlite3 ]; then
  cp db.sqlite3 "/tmp/epsu_backup/db.sqlite3.${STAMP}"
  echo "Saved SQLite copy -> /tmp/epsu_backup/db.sqlite3.${STAMP}"
fi
python manage.py dumpdata --natural-foreign --natural-primary -e contenttypes -e auth.Permission > "/tmp/epsu_backup/fixture_${STAMP}.json" || true

echo "=== 2. Checking Git status & branch ==="
git status -s
BRANCH="$(git rev-parse --abbrev-ref HEAD)"
echo "Current branch: ${BRANCH}"

echo "=== 3. Staging code changes (excluding db/backups) ==="
git reset
git add -A
# Keep local sqlite db and backup artifacts out of git if untracked
git reset -- db.sqlite3 "*.sqlite3" 2>/dev/null || true

if git diff --cached --quiet; then
  echo "No staged changes to commit."
else
  git commit -m "WIP: Codespaces CSRF, routing, and clearance testing (${STAMP})"
fi

echo "=== 4. Pushing to remote ==="
if git rev-parse --abbrev-ref --symbolic-full-name '@{u}' >/dev/null 2>&1; then
  git push
else
  git push -u origin "${BRANCH}"
fi

echo "=== 5. Generating shareable progress summary ==="
cat << SUMMARY > "/tmp/epsu_backup/PROGRESS_${STAMP}.md"
# EPSU SCMS — Progress Snapshot (${STAMP})
- Branch: ${BRANCH}
- Latest Commit: $(git log -1 --oneline)
- Repo URL: $(git remote get-url origin 2>/dev/null || echo "local-only")
- Completed:
  - Root URL redirect to /accounts/login/
  - Codespaces CSRF_TRUSTED_ORIGINS & proxy header setup
  - Migrations applied & seeded accounts verified (students, office staff, registrar)
  - Student dashboard verified for EPSU2500237 (Fitsum Berhe)
- Remaining / Next:
  - Debug why office staff (e.g., library_staff) cannot approve in the office view
  - Verify rejection note requirement, student re-request loop, and registrar finalization gate
SUMMARY

echo "Done. Local backups in /tmp/epsu_backup:"
ls -lh /tmp/epsu_backup
