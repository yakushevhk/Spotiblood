#!/usr/bin/env python3
"""Build honest visual comparisons against upstream's published screenshots.

Upstream runtime pairing is blocked by the missing system PipeWire development
files, so this compares our final native captures with the public screenshot
assets checked into the pinned upstream repository. It does not present those
fixed-size marketing/documentation captures as same-fixture runtime parity.
"""
import json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'docs'/'manual-close'
UPSTREAM=Path(sys.argv[2]) if len(sys.argv)>2 else ROOT.parent/'spotifast'
PAIRS=[
 ('home-dark','home-dark.webp','width-1280-dark-home.png'),
 ('home-light','home-light.webp','width-1280-light-home.png'),
 ('playlist-dark','playlist-dark.webp','home-quick-tile-open-playlist.png'),
 ('playlist-light','playlist-light.webp','light-quick-tile-open-playlist.png'),
 ('devices-dark','devices-dark.webp','devices-route-sidebar-click.png'),
 ('devices-light','devices-light.webp','devices-route-light.png'),
 ('lyrics-fullscreen-dark','../lyrics-fullscreen-dark.png','fullscreen-player.png'),
 ('lyrics-fullscreen-light','../lyrics-fullscreen-light.png','light-fullscreen-player.png'),
]
def run(cmd):return subprocess.run(cmd,text=True,capture_output=True)
def dim(path):
 r=run(['identify','-format','%w x %h',str(path)])
 return r.stdout.strip() if r.returncode==0 else ''

def metrics():
 rows=[]
 for name,up_name,our_name in PAIRS:
  up=(UPSTREAM/'docs/assets/images/home'/up_name).resolve()
  ours=OUT/'shots'/our_name
  row={'screen':name,'upstream_asset':str(up),'spotiblood_capture':str(ours),'available':up.exists() and ours.exists()}
  if row['available']:
   row['upstream_dimensions']=dim(up);row['spotiblood_dimensions']=dim(ours)
   row['dimension_match']=row['upstream_dimensions']==row['spotiblood_dimensions']
   if row['dimension_match']:
    # RMSE is only a coarse whole-image pixel difference. Different real upstream
    # fixture metadata, cover art and platform text rendering make high values expected.
    c=run(['compare','-metric','RMSE',str(up),str(ours),str(OUT/'shots'/f'diff-{name}.png')])
    row['whole_image_rmse_stderr']=c.stderr.strip()
    row['interpretation']='coarse pixel difference only; not a layout score because upstream artwork/metadata/text differ'
   else:
    row['interpretation']='not pixel-compared because the public upstream asset and final capture have different dimensions'
  rows.append(row)
 return rows
def montage():
 inputs=[]
 for name,up_name,our_name in PAIRS:
  up=(UPSTREAM/'docs/assets/images/home'/up_name).resolve();ours=OUT/'shots'/our_name
  if up.exists():inputs.append((up,f'upstream {name}'))
  if ours.exists():inputs.append((ours,f'spotiblood {name}'))
 if not inputs:return False
 mont=OUT/'upstream-comparison-montage.png'
 from PIL import Image,ImageDraw,ImageFont
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
 title_font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
 cell_w,cell_h,gap,pad,label_h=640,400,24,40,20
 cols=2; rows_n=(len(inputs)+cols-1)//cols
 title_h=24; row_h=label_h+12+cell_h
 canvas=Image.new('RGB',(pad*2+cols*cell_w+(cols-1)*gap,pad*2+title_h+12+rows_n*row_h+(rows_n-1)*gap),'white')
 draw=ImageDraw.Draw(canvas,'RGBA')
 draw.text((pad,pad),'Upstream public captures versus final native Spotiblood',fill='black',font=title_font)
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
 return mont.exists()
def main():
 rows=metrics();ok=montage()
 data={'upstream_reference':'published screenshot assets in pinned crmne/spotifast 2463f0208de7d80ff35203d95e1f795bebedb42a','runtime_pairing':'BLOCKED: upstream Linux build requires absent system libpipewire-0.3 development files; assets are fixed-size public captures, not same-fixture runtime output','pairs':rows,'montage':'upstream-comparison-montage.png' if ok else None}
 (OUT/'upstream-comparison.json').write_text(json.dumps(data,indent=2)+'\n')
 print(OUT/'upstream-comparison-montage.png' if ok else 'no montage')
if __name__=='__main__':main()
