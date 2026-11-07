#!/usr/bin/env bash
# Tabaghe GitHub Auto-Sync Script
set -e

MSG="${1:-chore: update carousel skill}"
echo "==== Syncing Tabaghe Skill to GitHub ===="
git add -A
if git diff-index --quiet HEAD --; then
  echo "No local changes to commit."
else
  git commit -m "$MSG"
fi
echo "Pushing to origin main..."
git push -u origin main
echo "✓ Sync to GitHub completed successfully!"
