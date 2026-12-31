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
 labels=[]
 for name,up_name,our_name in PAIRS:
  up=(UPSTREAM/'docs/assets/images/home'/up_name).resolve();ours=OUT/'shots'/our_name
  if up.exists():inputs.append(str(up));labels.append(f'upstream {name}')
  if ours.exists():inputs.append(str(ours));labels.append(f'spotiblood {name}')
 if not inputs:return False
 mont=OUT/'upstream-comparison-montage.png'
 # Label files directly because montage %-label expansion is unreliable across IM6 builds.
 labeled=[]
 for i,(src,label) in enumerate(zip(inputs,labels)):
  dst=OUT/'shots'/f'labeled-upstream-comparison-{i}.png'
  run(['convert',src,'-resize','640x400','-background','#ffffff','-gravity','north','-splice','0x24','-fill','black','-font','DejaVu-Sans','-pointsize','13','-annotate','+0+4',label,str(dst)])
  if dst.exists():labeled.append(str(dst))
 cmd=['montage',*labeled,'-tile','2x','-geometry','+8+8','-background','#ffffff',str(mont)]
 r=run(cmd)
 return r.returncode==0 and mont.exists()
def main():
 rows=metrics();ok=montage()
 data={'upstream_reference':'published screenshot assets in pinned crmne/spotifast 2463f0208de7d80ff35203d95e1f795bebedb42a','runtime_pairing':'BLOCKED: upstream Linux build requires absent system libpipewire-0.3 development files; assets are fixed-size public captures, not same-fixture runtime output','pairs':rows,'montage':'upstream-comparison-montage.png' if ok else None}
 (OUT/'upstream-comparison.json').write_text(json.dumps(data,indent=2)+'\n')
 print(OUT/'upstream-comparison-montage.png' if ok else 'no montage')
if __name__=='__main__':main()
