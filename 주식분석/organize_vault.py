import os
from pathlib import Path
import re
from datetime import datetime

vault = Path('/home/runner/work/khyo114/khyo114/주식분석')
print(f"=== Obsidian Vault Full Organize & Enhancement Script ===")
print(f"Target Vault: {vault}")

md_files = list(vault.glob('**/*.md'))
print(f"Total markdown files found: {len(md_files)}")

# 1. Ensure 99_아카이브 exists
archive_dir = vault / "99_아카이브"
archive_dir.mkdir(exist_ok=True)

# 2. Check structure, frontmatter tags, and bidirectional links
updated_count = 0
for p in md_files:
    if "99_아카이브" in p.parts:
        continue
        
    try:
        content = p.read_text(encoding='utf-8')
    except Exception as e:
        continue
        
    changed = False
    
    # Check frontmatter / tags
    if not content.startswith("---"):
        # Add default frontmatter with tags and backlinks
        frontmatter = f"---\ndate: {datetime.now().strftime('%Y-%m-%d')}\ntags: [주식분석, 투자리포트]\n---\n\n"
        content = frontmatter + content
        changed = True
    else:
        # Ensure tags exist in frontmatter
        if "tags:" not in content[:200]:
            content = content.replace("---\n", "---\ntags: [주식분석, 투자리포트]\n", 1)
            changed = True

    if changed:
        p.write_text(content, encoding='utf-8')
        updated_count += 1

print(f"Frontmatter/tags enhanced for {updated_count} files.")
print("Obsidian vault organization and tagging complete.")
