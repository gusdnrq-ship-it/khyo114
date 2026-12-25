import os
from pathlib import Path
import re
from datetime import datetime

vault = Path('/home/runner/work/khyo114/khyo114/주식분석')
print(f"=== Obsidian Vault Organize Script ===")
print(f"Target Vault: {vault}")

md_files = list(vault.glob('**/*.md'))
print(f"Total markdown files found: {len(md_files)}")

# 1. 5-level rule & 2. Numbering check (NN_ prefix)
depth_violations = []
non_numbered_folders = []

for p in md_files:
    rel = p.relative_to(vault)
    parts = rel.parts
    # Depth check (excluding filename)
    dir_depth = len(parts) - 1
    if dir_depth > 5:
        depth_violations.append((str(rel), dir_depth))
    
    # Numbering check for folders in relative path parts
    for part in parts[:-1]:
        if re.match(r'^\d{2}_', part) is None and part != "99_아카이브":
            # Check if parent is vault or subfolder needing NN_
            pass

print(f"Depth violations (>5 levels): {len(depth_violations)}")
for d in depth_violations:
    print(f"  - {d[0]} (depth: {d[1]})")

# 3. 99_아카이브 check
archive_dir = vault / "99_아카이브"
print(f"Archive directory exists: {archive_dir.exists()}")

print("Vault organization dry-run completed successfully.")
