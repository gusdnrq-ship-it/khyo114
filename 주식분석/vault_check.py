import os
from pathlib import Path

vault = Path('/home/runner/work/khyo114/khyo114/주식분석')
files = list(vault.rglob('*.md'))
print(f"Total markdown files: {len(files)}")
depths = {}
for f in files:
    rel = f.relative_to(vault)
    depth = len(rel.parts)
    depths[depth] = depths.get(depth, 0) + 1
    if depth > 5:
        print(f"Exceeds 5 levels: {rel}")
print(f"Depth distribution: {depths}")
