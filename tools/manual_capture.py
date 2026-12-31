#!/usr/bin/env python3
"""Native X11 workflow capture harness for the deterministic offline fixture.

The script performs real key/pointer input against a real native window. It does
not sign in, contact Spotify or use protected media. Screenshots are evidence,
not claims of live Spotify parity.
"""
import json, os, signal, subprocess, sys, time
from pathlib import Path

BIN=Path(sys.argv[1] if len(sys.argv)>1 else 'build/spotiblood-release').resolve()
OUT=Path(sys.argv[2] if len(sys.argv)>2 else 'docs/manual-close').resolve()
ENV=dict(os.environ,DISPLAY=os.environ.get('DISPLAY',':0'),XDG_CONFIG_HOME='/tmp/spotiblood-manual-config')

def run(args,check=False):
    return subprocess.run(args,env=ENV,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,check=check)

def find_window(pid):
    for _ in range(150):
        p=run(['xdotool','search','--pid',str(pid)])
        ids=p.stdout.strip().splitlines()
        if ids:return int(ids[-1])
        time.sleep(.02)
    raise RuntimeError('window not found')

def geom(wid):
    p=run(['xdotool','getwindowgeometry',str(wid)],check=True).stdout.splitlines()
    pos=next(x for x in p if 'Position:' in x)
    geo=next(x for x in p if 'Geometry:' in x)
    xy=pos.split('Position:')[1].split('(')[0].strip().split(',')
    wh=geo.split('Geometry:')[1].strip().split('x')
    return int(xy[0]),int(xy[1]),int(wh[0]),int(wh[1])

def activate(wid):run(['xdotool','windowactivate',str(wid)]);time.sleep(.08)
def key(wid,seq):run(['xdotool','key','--window',str(wid),seq]);time.sleep(.32)
def type_text(wid,text):run(['xdotool','type','--window',str(wid),'--delay','45',text]);time.sleep(.18)
def click(wid,x,y,button=1,extra=None):
    gx,gy,w,h=geom(wid)
    args=['xdotool','mousemove',str(gx+x),str(gy+y)]
    if extra:args += ['keydown',extra]
    args += ['click',str(button)]
    if extra:args += ['keyup',extra]
    run(args);time.sleep(.3)
def resize(wid,width,height=800):run(['wmctrl','-i','-r',str(wid),'-e',f'0,80,70,{width},{height}']);time.sleep(.32)
def shot(wid,name):
    path=OUT/'shots'/f'{name}.png';path.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(['import','-window',str(wid),str(path)],env=ENV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return str(path.relative_to(OUT)) if path.exists() else 'capture-failed'

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    proc=subprocess.Popen([str(BIN)],env=ENV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
    log=[]
    try:
        wid=find_window(proc.pid);activate(wid)
        def record(name,action,evidence='',result='native-x11-captured'):
            log.append({'action':name,'input':action,'result':result,'evidence':evidence})
        # Width/theme baseline: genuine native captures across requested widths.
        for width in (320,768,1280,1440,1920):
            resize(wid,width,800)
            evidence=shot(wid,f'width-{width}-dark-home')
            record(f'dark Home responsive width {width}',f'wmctrl resize {width}x800',evidence)
        resize(wid,1280,800)
        # Theme and language through the palette, using the keyboard activation path.
        key(wid,'ctrl+k');evidence=shot(wid,'palette-open')
        record('open command palette','Ctrl+K',evidence)
        type_text(wid,'theme');key(wid,'Return');time.sleep(.8)
        evidence=shot(wid,'light-home-after-palette-theme')
        record('switch to light theme through palette','Ctrl+K, type theme, Enter',evidence)
        for width in (320,768,1280,1440,1920):
            resize(wid,width,800)
            evidence=shot(wid,f'width-{width}-light-home')
            record(f'light Home responsive width {width}',f'wmctrl resize {width}x800',evidence)
        resize(wid,1280,800)
        # Restore dark for contrast-sensitive remaining captures.
        key(wid,'ctrl+k');type_text(wid,'theme');key(wid,'Return');time.sleep(.8)
        record('restore dark theme through palette','Ctrl+K, type theme, Enter',shot(wid,'dark-restored'))
        # Main routes and overlays.
        for name,seq in [('search route','ctrl+f'),('library route','ctrl+l'),('home route','ctrl+h'),('settings route','ctrl+comma'),('shortcut help','ctrl+slash')]:
            key(wid,seq)
            evidence=shot(wid,name.replace(' ','-'))
            record(name,seq,evidence)
        key(wid,'Escape')
        # Command palette filtering and navigation.
        key(wid,'ctrl+k');type_text(wid,'library');evidence=shot(wid,'palette-filtered-library')
        record('filter command palette to library','Ctrl+K, type library',evidence)
        key(wid,'Return');time.sleep(.8);evidence=shot(wid,'palette-navigated-library')
        record('navigate using palette result','Enter on first matching command',evidence)
        # Keyboard playback and appearance state transitions.
        for name,seq in [('pause/play transport','space'),('mini player','ctrl+m'),('leave mini player','ctrl+m'),('fullscreen player','f'),('leave fullscreen player','f'),('mute toggle','m'),('shuffle toggle','s'),('repeat cycle','r'),('lyrics route','l'),('queue panel show','q'),('queue panel hide','q'),('sidebar hide','ctrl+b'),('sidebar show','ctrl+b'),('font zoom in','ctrl+equal'),('font zoom out','ctrl+minus'),('font zoom reset','ctrl+0'),('current artist route','ctrl+shift+a'),('current album route','ctrl+shift+b'),('back navigation','alt+Left'),('forward navigation','alt+Right'),('volume down','ctrl+Down'),('volume up','ctrl+Up'),('seek backward','ctrl+shift+Left'),('seek forward','ctrl+shift+Right'),('next track','ctrl+Right'),('previous track','ctrl+Left')]:
            key(wid,seq)
            evidence=shot(wid,name.replace(' ','-').replace('/','-'))
            record(name,seq,evidence)
        # Pointer interactions on a track row: row positions are approximate but deterministic at 1280x800 fixture layout.
        key(wid,'ctrl+shift+b')
        click(wid,640,430,button=3)
        evidence=shot(wid,'anchored-track-context-menu')
        record('open anchored track context menu','right click first visible track row',evidence)
        key(wid,'Escape')
        click(wid,1129,345)
        evidence=shot(wid,'multiselect-first-row')
        record('toggle multiselect on first row','click first visible row batch-selection checkbox',evidence)
        click(wid,1129,408)
        evidence=shot(wid,'multiselect-second-row')
        record('extend multiselect to second row','click second visible row batch-selection checkbox',evidence)
        # Finish in Settings so feature gates and synthetic media probe are captured.
        key(wid,'ctrl+comma')
        for _ in range(7):click(wid,700,500,button=5)
        evidence=shot(wid,'settings-feature-gates')
        record('open and scroll settings feature gates','Ctrl+comma then seven wheel-down events',evidence)
    finally:
        if proc.poll() is None:
            try:os.killpg(proc.pid,signal.SIGTERM)
            except ProcessLookupError:pass
            try:proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                try:os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                proc.wait(timeout=2)
    (OUT/'actions.json').write_text(json.dumps(log,indent=2)+'\n')
    with (OUT/'actions.tsv').open('w') as f:
        f.write('action\tinput\tresult\tevidence\n')
        for row in log:f.write('\t'.join([row['action'],row['input'],row['result'],row['evidence']])+'\n')
    print(f'captured {len(log)} actions in {OUT}')

if __name__=='__main__':main()
