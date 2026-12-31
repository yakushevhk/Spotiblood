#!/usr/bin/env python3
"""Validate documented parity evidence files and final manual-capture invariants."""
import csv,hashlib,json,sys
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
    if len(actions)!=224:failures.append(f'expected 224 manual actions, found {len(actions)}')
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
try:
    from PIL import Image
    for width in (320,768,1280,1440,1920):
        rel=root/'docs/manual-close/shots'/f'width-{width}-dark-home.png'
        if rel.exists():
            im=Image.open(rel).convert('RGB');px=im.load();y=min(400,im.height-1)
            unpainted=sum(px[x,y]==(0,0,0) for x in range(max(0,im.width-50),im.width))
            if unpainted>=45:failures.append(f'{rel.relative_to(root)} has a pure-black unpainted trailing resize region')
except ImportError:
    failures.append('Pillow is required for resize evidence validation')
for rel in ('docs/manual-close/responsive-theme-montage.png','docs/manual-close/upstream-comparison.json','docs/manual-close/visual-diff-metrics.json','docs/manual-close/interaction-evidence.mp4','docs/manual-close/capture-manifest.json','docs/manual-close/interaction-evidence.json'):
    if not (root/rel).exists():failures.append(f'missing {rel}')
for first,second in (
    ('modal-focus-trap-wraps-to-last.png','modal-focus-trap-returns-first.png'),
    ('palette-focus-trap-wraps-to-last.png','palette-focus-trap-returns-field.png'),
):
    a=root/'docs/manual-close/shots'/first;b=root/'docs/manual-close/shots'/second
    if a.exists() and b.exists() and a.read_bytes()==b.read_bytes():
        failures.append(f'focus-trap captures are byte-identical, so redraw/focus evidence is ambiguous: {first} == {second}')
manifest_path=root/'docs/manual-close/capture-manifest.json'
binary=root/'build/spotiblood-release'
if manifest_path.exists() and binary.exists():
    manifest_sha=json.loads(manifest_path.read_text()).get('binary_sha256')
    current_sha=hashlib.sha256(binary.read_bytes()).hexdigest()
    if manifest_sha != current_sha:failures.append(f'capture manifest artifact mismatch: {manifest_sha} != {current_sha}')
    interaction_path=root/'docs/manual-close/interaction-evidence.json'
    if interaction_path.exists():
        interaction=json.loads(interaction_path.read_text())
        interaction_sha=interaction.get('binary_sha256')
        if interaction_sha != current_sha:failures.append(f'interaction evidence artifact mismatch: {interaction_sha} != {current_sha}')
        interaction_actions=interaction.get('actions',[])
        if len(interaction_actions)!=9:failures.append(f'expected 9 recorded interaction actions, found {len(interaction_actions)}')

for rel in ('docs/manual-close/upstream-comparison-montage.png','docs/screenshots/upstream-spotifast-home.png','docs/raw/upstream-visual-assets.json'):
    if (root/rel).exists():failures.append(f'protected upstream imagery artifact must stay withdrawn: {rel}')
for path in (root/'docs/manual-close/shots').glob('diff-*.png') if (root/'docs/manual-close/shots').exists() else []:
    failures.append(f'upstream-derived diff imagery must stay withdrawn: {path.relative_to(root)}')

if failures:
    print('evidence invariant failures:')
    for failure in failures:print(f'- {failure}')
    sys.exit(1)
sys.exit(1 if missing else 0)
