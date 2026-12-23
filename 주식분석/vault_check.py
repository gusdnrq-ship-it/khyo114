import os
from pathlib import Path

vault = Path('/home/runner/work/khyo114/khyo114/주식분석')
print('Scanning vault:', vault)
md_files = list(vault.glob('**/*.md'))
print('Total markdown files:', len(md_files))

for p in md_files[:10]:
    rel = p.relative_to(vault)
    parts = rel.parts
    print(f'Path: {rel}, Depth: {len(parts)}')
