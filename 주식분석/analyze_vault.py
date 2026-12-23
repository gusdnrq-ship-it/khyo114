import os
from pathlib import Path

vault = Path('/home/runner/work/khyo114/khyo114/주식분석')
md_files = list(vault.glob('**/*.md'))

depth_counts = {}
numbered_folders = 0
unNumbered_folders = 0
archive_count = 0

for p in md_files:
    rel = p.relative_to(vault)
    depth = len(rel.parts)
    depth_counts[depth] = depth_counts.get(depth, 0) + 1
    
    if '99_아카이브' in rel.parts or '99_Archive' in rel.parts:
        archive_count += 1

print('Depth distribution:', depth_counts)
print('Total files in 99_ 아카이브:', archive_count)

# Check folder naming prefixes (NN_)
folders = set(p.parent for p in md_files)
for f in folders:
    rel_f = f.relative_to(vault)
    if str(rel_f) == '.':
        continue
    first_part = rel_f.parts[0]
    if first_part[:2].isdigit() and first_part[2:3] == '_':
        numbered_folders += 1
    else:
        unNumbered_folders += 1

print(f'Numbered root/sub folders (NN_): {numbered_folders}')
print(f'Unnumbered folders: {unNumbered_folders}')
