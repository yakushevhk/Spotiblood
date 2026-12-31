#!/usr/bin/env python3
"""Native X11 workflow capture harness for the deterministic offline fixture.

The script performs real key/pointer input against a real native window. It does
not sign in, contact Spotify or use protected media. Screenshots are evidence,
not claims of live Spotify parity.
"""
import json, os, shutil, signal, subprocess, sys, time
from pathlib import Path

BIN=Path(sys.argv[1] if len(sys.argv)>1 else 'build/spotiblood-release').resolve()
OUT=Path(sys.argv[2] if len(sys.argv)>2 else 'docs/manual-close').resolve()
CONFIG='/tmp/spotiblood-manual-config'
ENV=dict(os.environ,DISPLAY=os.environ.get('DISPLAY',':0'),XDG_CONFIG_HOME=CONFIG)

def run(args,check=False):
    return subprocess.run(args,env=ENV,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,check=check)

def find_window(pid):
    for _ in range(150):
        p=run(['wmctrl','-l','-p'])
        for line in p.stdout.splitlines():
            parts=line.split()
            if len(parts) >= 3 and parts[2] == str(pid):
                return int(parts[0],16)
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
def move(wid,x,y):
    gx,gy,w,h=geom(wid)
    run(['xdotool','mousemove',str(gx+x),str(gy+y)]);time.sleep(.35)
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
    shutil.rmtree(CONFIG,ignore_errors=True)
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
        move(wid,350,200)
        evidence=shot(wid,'home-quick-tile-hover-play')
        record('reveal quick-access tile hover playback control','mouse hover first horizontal quick tile',evidence)
        click(wid,350,200)
        evidence=shot(wid,'home-quick-tile-open-playlist')
        record('open first Home quick-access tile','mouse click on first horizontal quick tile',evidence)
        key(wid,'alt+Left')
        move(wid,360,570)
        evidence=shot(wid,'home-card-hover-play')
        record('reveal shelf card hover playback control','mouse hover first fixed-width shelf card',evidence)
        click(wid,1237,619)
        evidence=shot(wid,'home-shelf-page-two')
        record('page Home card shelf right','mouse click circular shelf right arrow',evidence)
        click(wid,296,619)
        evidence=shot(wid,'home-shelf-page-one-restored')
        record('page Home card shelf left','mouse click circular shelf left arrow',evidence)
        click(wid,360,570)
        evidence=shot(wid,'home-card-open-playlist')
        record('open playlist from shelf card body','mouse click first shelf card outside hover play control',evidence)
        key(wid,'alt+Left')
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
        move(wid,350,200)
        click(wid,350,200)
        evidence=shot(wid,'light-quick-tile-open-playlist')
        record('open first Home quick-access tile in light theme','mouse click on first horizontal quick tile while light theme active',evidence)
        key(wid,'alt+Left')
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
            if name == 'fullscreen player':resize(wid,1240,800)
            key(wid,seq)
            evidence=shot(wid,name.replace(' ','-').replace('/','-'))
            record(name,seq,evidence)
            if name == 'fullscreen player':
                key(wid,'ctrl+k');type_text(wid,'theme');key(wid,'Return');time.sleep(.8)
                light_evidence=shot(wid,'light-fullscreen-player')
                record('fullscreen player in light theme','Ctrl+K, type theme, Enter while fullscreen',light_evidence)
                key(wid,'ctrl+k');type_text(wid,'theme');key(wid,'Return');time.sleep(.8)
                record('restore fullscreen player dark theme','Ctrl+K, type theme, Enter while fullscreen',shot(wid,'fullscreen-dark-restored'))
            if name == 'leave fullscreen player':resize(wid,1280,800)
        # Exercise Library tabs, sorting, pinning and slash-folder creation before the edit flow.
        key(wid,'ctrl+l')
        for label,x in [('playlists',374),('albums',454),('artists',532),('podcasts',612),('all',305)]:
            click(wid,x,216)
            evidence=shot(wid,f'library-tab-{label}')
            record(f'open Library {label} tab',f'mouse click {label} tab',evidence)
        click(wid,710,216)
        evidence=shot(wid,'library-sort-changed')
        record('cycle Library sorting mode','mouse click Sort control',evidence)
        click(wid,227,361)
        evidence=shot(wid,'library-pin-toggled')
        record('toggle playlist pin from sidebar','mouse click Liked Songs pin control',evidence)
        # Create and edit an offline playlist through the real controls. Coordinates target the
        # wide deterministic 1280x800 layout; every step is captured so mis-hit evidence is visible.
        click(wid,600,280)
        type_text(wid,'Parity/Local')
        evidence=shot(wid,'playlist-create-name-entered')
        record('type offline playlist name','mouse focus New playlist name then type Parity local',evidence)
        click(wid,1155,280)
        evidence=shot(wid,'playlist-created-empty')
        record('create offline playlist','mouse click Create playlist',evidence)
        click(wid,600,384)
        key(wid,'ctrl+a')
        type_text(wid,'Parity/Renamed')
        click(wid,600,430)
        key(wid,'ctrl+a')
        type_text(wid,'Synthetic edit evidence')
        evidence=shot(wid,'playlist-edit-fields-entered')
        record('edit offline playlist details','mouse focus edit fields, Ctrl+A, type replacement text',evidence)
        click(wid,340,473)
        evidence=shot(wid,'playlist-edit-saved')
        record('save offline playlist details','mouse click Save details',evidence)
        key(wid,'ctrl+h')
        # Queue tabs and destructive clear are real state transitions, then the panel is hidden again.
        key(wid,'q')
        click(wid,1110,77)
        evidence=shot(wid,'queue-recent-tab')
        record('open Recent queue history tab','mouse click Recent in queue panel',evidence)
        click(wid,1005,77)
        evidence=shot(wid,'queue-tab-restored')
        record('restore Queue tab','mouse click Queue in queue panel',evidence)
        click(wid,1178,29)
        evidence=shot(wid,'queue-clear-clicked')
        record('clear local queue through queue panel','mouse click Clear in queue panel',evidence)
        key(wid,'q')
        # Pointer interactions on a track row: row positions are approximate but deterministic at 1280x800 fixture layout.
        key(wid,'ctrl+shift+b')
        click(wid,640,430,button=3)
        evidence=shot(wid,'anchored-track-context-menu')
        record('open anchored track context menu','right click first visible track row',evidence)
        click(wid,704,488)
        evidence=shot(wid,'context-play-next-activated')
        record('activate Play next from anchored context menu','mouse click Play next menu action',evidence)
        key(wid,'Escape')
        click(wid,1129,345)
        evidence=shot(wid,'multiselect-first-row')
        record('toggle multiselect on first row','click first visible row batch-selection checkbox',evidence)
        click(wid,1129,453)
        evidence=shot(wid,'multiselect-second-row')
        record('extend multiselect to second row after batch bar appears','click second visible row batch-selection checkbox',evidence)
        click(wid,390,121)
        evidence=shot(wid,'batch-like-selected')
        record('apply like to selected rows','click Like selected in batch action bar',evidence)
        click(wid,520,121)
        evidence=shot(wid,'batch-clear-selection')
        record('clear batch selection','click Clear selection in batch action bar',evidence)
        key(wid,'ctrl+k');type_text(wid,'theme');key(wid,'Return');time.sleep(.8)
        click(wid,80,236)
        evidence=shot(wid,'devices-route-light')
        record('open Devices route in light theme','palette theme toggle then mouse click Devices sidebar destination',evidence)
        key(wid,'ctrl+k');type_text(wid,'theme');key(wid,'Return');time.sleep(.8)
        click(wid,80,236)
        evidence=shot(wid,'devices-route-sidebar-click')
        record('open Devices route through sidebar','mouse click Devices sidebar destination',evidence)
        # Finish in Settings so feature gates and synthetic media probe are captured.
        key(wid,'ctrl+comma')
        for _ in range(4):key(wid,'Page_Down')
        evidence=shot(wid,'settings-interface-after-page-scroll')
        record('scroll settings with keyboard paging','Ctrl+comma then PageDown x4',evidence)
        for _ in range(8):click(wid,1200,650,button=5)
        evidence=shot(wid,'settings-feature-gates')
        record('continue settings scroll with mouse wheel','eight wheel-down events near the settings scroll edge',evidence)
        # Restart against the same isolated config and verify the locally edited/pinned library survives.
        os.killpg(proc.pid,signal.SIGTERM)
        try:proc.wait(2)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid,signal.SIGKILL);proc.wait(2)
        record('restart native app with same isolated configuration','SIGTERM then relaunch deterministic binary','process-restart')
        proc=subprocess.Popen([str(BIN)],env=ENV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
        wid=find_window(proc.pid);activate(wid)
        key(wid,'ctrl+l')
        evidence=shot(wid,'library-persistence-after-restart')
        record('verify local library persistence after restart','relaunch then Ctrl+L library inspection',evidence)
        key(wid,'ctrl+h')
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
