#!/usr/bin/env python3
"""
Workspace cleanup script for Journaler.
Removes temp files and archives completed projects.
"""

import os
import shutil
import argparse
from datetime import datetime, timedelta
from pathlib import Path

# Configuration
WORKSPACE = Path(os.environ.get("OPENCLAW_WORKSPACE", str(Path(__file__).resolve().parents[3])))
ARCHIVE_DIR = WORKSPACE / "archive"
PROTECTED_DIRS = {"skills", "research", "memory"}
TEMP_EXTENSIONS = {".tmp", ".temp", ".bak", ".swp", ".log"}

def should_cleanup_file(filepath, dry_run=False):
    """Check if file should be cleaned up."""
    # Skip protected directories
    for protected in PROTECTED_DIRS:
        if protected in filepath.parts:
            return False

    # Check file age
    if not filepath.exists():
        return False

    file_age = datetime.now() - datetime.fromtimestamp(filepath.stat().st_mtime)

    # Only process files older than 1 day
    if file_age < timedelta(days=1):
        return False

    # Check extension
    if filepath.suffix.lower() in TEMP_EXTENSIONS:
        return True

    return False

def should_archive_research(filepath):
    """Check if research report should be archived."""
    # Archive old research_report_*.md files
    if filepath.name.startswith("research_report_") and filepath.suffix == ".md":
        file_age = datetime.now() - datetime.fromtimestamp(filepath.stat().st_mtime)
        # Archive files older than 30 days
        if file_age > timedelta(days=30):
            return True
    return False

def cleanup_temp_files(dry_run=False):
    """Remove temporary files."""
    temp_files = []

    for item in WORKSPACE.rglob("*"):
        if item.is_file():
            if should_cleanup_file(item, dry_run):
                temp_files.append(item)

    if not temp_files:
        print("✓ No temporary files to clean")
        return

    print(f"\n🧹 Found {len(temp_files)} temporary file(s) to clean:")
    for f in temp_files:
        rel_path = f.relative_to(WORKSPACE)
        if dry_run:
            print(f"  [DRY RUN] Would remove: {rel_path}")
        else:
            print(f"  Removing: {rel_path}")
            f.unlink()

    if not dry_run:
        print(f"✓ Cleaned {len(temp_files)} temporary file(s)")

def archive_research_reports(dry_run=False):
    """Archive old research reports."""
    research_dir = WORKSPACE / "research"
    if not research_dir.exists():
        return

    archive_date_dir = ARCHIVE_DIR / "research" / datetime.now().strftime("%Y-%m")
    archive_date_dir.mkdir(parents=True, exist_ok=True)

    old_reports = []

    for item in research_dir.glob("research_report_*.md"):
        if should_archive_research(item):
            old_reports.append(item)

    if not old_reports:
        print("✓ No research reports to archive")
        return

    print(f"\n📦 Found {len(old_reports)} research report(s) to archive:")
    for report in old_reports:
        dest = archive_date_dir / report.name
        rel_path = report.relative_to(WORKSPACE)

        if dry_run:
            print(f"  [DRY RUN] Would move: {rel_path} → archive/research/{datetime.now().strftime('%Y-%m')}/{report.name}")
        else:
            print(f"  Moving: {rel_path}")
            shutil.move(str(report), str(dest))

    if not dry_run:
        print(f"✓ Archived {len(old_reports)} research report(s) to {archive_date_dir.relative_to(WORKSPACE)}")

def cleanup_workspace(dry_run=False):
    """Main cleanup function."""
    print(f"🧹 Workspace cleanup: {WORKSPACE}")
    print(f"Archive directory: {ARCHIVE_DIR}")
    print(f"Mode: {'DRY RUN' if dry_run else 'ACTIVE'}\n")

    cleanup_temp_files(dry_run)
    archive_research_reports(dry_run)

    if dry_run:
        print("\n⚠️  This was a dry run. Run without --dry-run to apply changes.")
    else:
        print("\n✓ Workspace cleanup complete")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Clean up OpenClaw workspace")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without applying")
    args = parser.parse_args()

    cleanup_workspace(dry_run=args.dry_run)
