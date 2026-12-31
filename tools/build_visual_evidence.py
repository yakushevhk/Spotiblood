#!/usr/bin/env python3
"""Build montage and same-app dark/light difference metrics from captured native screenshots."""
import hashlib, json, subprocess, sys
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
repo=Path(__file__).resolve().parents[1]
binary=repo/'build'/'spotiblood-release'
manifest={'binary_sha256':hashlib.sha256(binary.read_bytes()).hexdigest() if binary.exists() else 'not recorded','actions_tsv':'actions.tsv','shots_dir':'shots','note':'manifest generated against the exact release artifact used for this capture set; screenshots contain synthetic fixture color artwork only'}
(root/'capture-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
inputs=[]
for width in (320,768,1280,1440,1920):
    for theme in ('dark','light'):
        p=shots/f'width-{width}-{theme}-home.png'
        if p.exists():inputs += [(p,f'{width}px {theme} Home')]
mont=root/'responsive-theme-montage.png'
if inputs:
    from PIL import Image,ImageDraw,ImageFont
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
    title_font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
    cell_w,cell_h,gap,pad,label_h=460,250,24,40,20
    cols=2; rows_n=(len(inputs)+cols-1)//cols
    title_h=24
    row_h=label_h+12+cell_h
    canvas=Image.new('RGB',(pad*2+cols*cell_w+(cols-1)*gap,pad*2+title_h+12+rows_n*row_h+(rows_n-1)*gap),'white')
    draw=ImageDraw.Draw(canvas,'RGBA')
    draw.text((pad,pad),'Spotiblood responsive Home evidence',fill='black',font=title_font)
    for i,(src,label) in enumerate(inputs):
        col=i%cols; row=i//cols
        x0=pad+col*(cell_w+gap); y0=pad+title_h+12+row*(row_h+gap)
        bbox=draw.textbbox((0,0),label,font=font)
        draw.text((x0+(cell_w-(bbox[2]-bbox[0]))//2,y0),label,fill='black',font=font)
        im=Image.open(src).convert('RGB'); im.thumbnail((cell_w,cell_h),Image.Resampling.LANCZOS)
        ix=x0+(cell_w-im.width)//2; iy=y0+label_h+12+(cell_h-im.height)//2
        canvas.paste(im,(ix,iy))
        draw.rectangle((ix,iy,ix+im.width-1,iy+im.height-1),outline=(0,0,0,31),width=1)
    canvas.save(mont)
print(mont)
