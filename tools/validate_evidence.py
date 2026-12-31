#!/usr/bin/env python3
"""Validate documented parity evidence files and final manual-capture invariants."""
import csv,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
missing=[];rows=0
with (root/'docs/source-anchor-matrix.tsv').open() as f:
    for row in csv.DictReader(f,delimiter='\t'):
        rows+=1
        raw=row.get('evidence','')
        for piece in raw.replace(';',' ').split():
            piece=piece.strip().strip(',')
            if piece.startswith('docs/') and not (root/piece).exists():missing.append((row.get('upstream_anchor',''),piece))
print(f'matrix rows={rows} missing_evidence={len(missing)}')
for anchor,path in missing:print(f'{anchor}\t{path}')

failures=[]
actions_path=root/'docs/manual-close/actions.tsv'
if not actions_path.exists():
    failures.append('missing docs/manual-close/actions.tsv')
else:
    with actions_path.open() as f:
        actions=list(csv.DictReader(f,delimiter='\t'))
    print(f'manual actions={len(actions)}')
    if len(actions)!=219:failures.append(f'expected 219 manual actions, found {len(actions)}')
    bad=[row for row in actions if 'capture-failed' in row.get('evidence','')]
    if bad:failures.append(f'{len(bad)} manual actions have capture-failed evidence')
    for row in actions:
        ev=row.get('evidence','')
        if ev.startswith('shots/') or ev.startswith('logs/'):
            if not (root/'docs/manual-close'/ev).exists():failures.append(f'missing manual evidence {ev}')
    expected_clipboard={
        'logs/clipboard-track-copy-title.txt':'Rosewood',
        'logs/clipboard-track-copy-artists.txt':'Bonobo',
        'logs/clipboard-track-copy-link.txt':'https://open.spotify.com/track/rosewood',
    }
    for rel,want in expected_clipboard.items():
        path=root/'docs/manual-close'/rel
        if not path.exists():failures.append(f'missing semantic clipboard evidence {rel}')
        elif path.read_text() != want:failures.append(f'unexpected clipboard content in {rel}: {path.read_text()!r}')

for width in (320,768,1280,1440,1920):
    for theme in ('dark','light'):
        rel=root/'docs/manual-close/shots'/f'width-{width}-{theme}-home.png'
        if not rel.exists():failures.append(f'missing {rel.relative_to(root)}')
for rel in ('docs/manual-close/responsive-theme-montage.png','docs/manual-close/upstream-comparison.json','docs/manual-close/visual-diff-metrics.json'):
    if not (root/rel).exists():failures.append(f'missing {rel}')
for rel in ('docs/manual-close/upstream-comparison-montage.png','docs/screenshots/upstream-spotifast-home.png','docs/raw/upstream-visual-assets.json'):
    if (root/rel).exists():failures.append(f'protected upstream imagery artifact must stay withdrawn: {rel}')
for path in (root/'docs/manual-close/shots').glob('diff-*.png') if (root/'docs/manual-close/shots').exists() else []:
    failures.append(f'upstream-derived diff imagery must stay withdrawn: {path.relative_to(root)}')

if failures:
    print('evidence invariant failures:')
    for failure in failures:print(f'- {failure}')
    sys.exit(1)
sys.exit(1 if missing else 0)
