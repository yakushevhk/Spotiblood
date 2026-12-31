#!/usr/bin/env python3
"""Validate that documented evidence files referenced by the parity matrix exist."""
import csv,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
missing=[];rows=0
with (root/'docs/source-anchor-matrix.tsv').open() as f:
    for row in csv.DictReader(f,delimiter='\t'):
        rows+=1
        raw=row.get('screenshot_or_log','')
        for piece in raw.replace(';',' ').split():
            piece=piece.strip().strip(',')
            if piece.startswith('docs/') and not (root/piece).exists():missing.append((row.get('upstream_anchor',''),piece))
print(f'matrix rows={rows} missing_evidence={len(missing)}')
for anchor,path in missing:print(f'{anchor}\t{path}')
sys.exit(1 if missing else 0)
