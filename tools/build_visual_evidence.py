#!/usr/bin/env python3
"""Build montage and same-app dark/light difference metrics from captured native screenshots."""
import json, subprocess, sys
from pathlib import Path
root=Path(sys.argv[1] if len(sys.argv)>1 else 'docs/manual-close')
shots=root/'shots'
rows=[]
for width in (320,768,1280,1440,1920):
    dark=shots/f'width-{width}-dark-home.png'; light=shots/f'width-{width}-light-home.png'
    row={'width':width,'dark':str(dark.relative_to(root)),'light':str(light.relative_to(root))}
    if dark.exists() and light.exists():
        p=subprocess.run(['compare','-metric','RMSE',str(dark),str(light),str(shots/f'width-{width}-theme-diff.png')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        row['theme_rmse_stderr']=p.stderr.strip()
        row['note']='same Spotiblood fixture/app/theme pair, not an upstream-native comparison'
    rows.append(row)
(root/'visual-diff-metrics.json').write_text(json.dumps(rows,indent=2)+'\n')
inputs=[]
for width in (320,768,1280,1440,1920):
    for theme in ('dark','light'):
        p=shots/f'width-{width}-{theme}-home.png'
        if p.exists():inputs += [str(p)]
mont=root/'responsive-theme-montage.png'
if inputs:
    subprocess.run(['montage','-label','%f',*inputs,'-font','DejaVu-Sans','-fill','black','-pointsize','12','-thumbnail','480x270','-tile','2x','-geometry','+8+8','-background','#ffffff',str(mont)],check=False)
print(mont)
