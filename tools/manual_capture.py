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
def key(wid,seq):run(['xdotool','key','--window',str(wid),seq]);time.sleep(.5)
def shift_tab(wid):
    # XTest can report ISO_Left_Tab unreliably when Shift+Tab is emitted as one chord.
    # Use real global modifier transitions rather than window-scoped synthetic modifier events;
    # the latter can leave Shift logically stuck and make the following plain Tab another reverse step.
    run(['xdotool','keydown','Shift_L']);time.sleep(.14)
    run(['xdotool','key','Tab']);time.sleep(.08)
    run(['xdotool','keyup','Shift_L']);time.sleep(.55)
def type_text(wid,text):run(['xdotool','type','--window',str(wid),'--delay','45',text]);time.sleep(.18)
def move(wid,x,y):
    gx,gy,w,h=geom(wid)
    run(['xdotool','mousemove',str(gx+x),str(gy+y)]);time.sleep(.35)
def click(wid,x,y,button=1,extra=None):
    gx,gy,w,h=geom(wid)
    run(['xdotool','mousemove',str(gx+x),str(gy+y)])
    if extra:
        # XTest modifier state can race a click issued in the same xdotool command;
        # a short settle is required for reliable Shift/Ctrl-click evidence.
        run(['xdotool','keydown',extra]);time.sleep(.12)
    run(['xdotool','click',str(button)])
    if extra:
        time.sleep(.06);run(['xdotool','keyup',extra])
    time.sleep(.58)
def double_click(wid,x,y):
    gx,gy,w,h=geom(wid)
    run(['xdotool','mousemove',str(gx+x),str(gy+y),'click','1','click','1']);time.sleep(.55)
def drag(wid,x,y,x2,y2,steps=7):
    gx,gy,w,h=geom(wid)
    run(['xdotool','mousemove',str(gx+x),str(gy+y),'mousedown','1'])
    time.sleep(.08)
    for step in range(1,steps+1):
        xx=x+(x2-x)*step/steps; yy=y+(y2-y)*step/steps
        run(['xdotool','mousemove',str(gx+int(xx)),str(gy+int(yy))]);time.sleep(.035)
    run(['xdotool','mouseup','1']);time.sleep(.6)
def shift_wheel(wid,x,y,button=5,count=1):
    gx,gy,w,h=geom(wid)
    run(['xdotool','mousemove',str(gx+x),str(gy+y)])
    run(['xdotool','keydown','Shift_L']);time.sleep(.14)
    for _ in range(count):
        run(['xdotool','click',str(button)]);time.sleep(.06)
    run(['xdotool','keyup','Shift_L']);time.sleep(.55)
def resize(wid,width,height=800):run(['wmctrl','-i','-r',str(wid),'-e',f'0,80,70,{width},{height}']);time.sleep(1.2)
def blank_capture(path):
    try:
        from PIL import Image
        im=Image.open(path).convert('RGB')
        return max(channel[1] for channel in im.getextrema()) <= 2
    except Exception:
        return False

def shot(wid,name):
    path=OUT/'shots'/f'{name}.png';path.parent.mkdir(parents=True,exist_ok=True)
    for attempt in range(5):
        subprocess.run(['import','-window',str(wid),str(path)],env=ENV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        if not path.exists() or not blank_capture(path):
            break
        time.sleep(.55)
    return str(path.relative_to(OUT)) if path.exists() else 'capture-failed'

def text_evidence(name,text):
    path=OUT/'logs'/f'{name}.txt';path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(text)
    return str(path.relative_to(OUT))

def clipboard_text():
    p=run(['xclip','-selection','clipboard','-o'])
    return p.stdout if p.returncode==0 else 'clipboard unreadable: '+p.stderr.strip()

def main():
    # Rebuilt evidence directories must not retain captures from an older binary.
    if OUT.exists(): shutil.rmtree(OUT)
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
        time.sleep(.9)
        # Fresh-window keyboard traversal and activation before pointer input moves focus.
        key(wid,'Tab')
        evidence=shot(wid,'focus-tab-home')
        record('move keyboard focus to first native control','Tab from fresh Home window',evidence)
        key(wid,'Tab')
        evidence=shot(wid,'focus-tab-search')
        record('move keyboard focus to next native control','second Tab in sidebar traversal order',evidence)
        shift_tab(wid)
        evidence=shot(wid,'focus-shift-tab-back-home')
        record('move keyboard focus backward','Shift+Tab after forward traversal',evidence)
        key(wid,'Tab')
        key(wid,'Return')
        evidence=shot(wid,'focus-enter-activated-search')
        record('activate focused Search navigation control','Tab then Enter on keyboard-focused native button',evidence)
        key(wid,'ctrl+h')
        evidence=shot(wid,'focus-activation-home-restored')
        record('restore Home after keyboard focus activation','Ctrl+H',evidence)
        for label,y in [('home',76),('search',116),('library',156),('lyrics',196),('devices',236),('settings',276)]:
            click(wid,80,y)
            evidence=shot(wid,f'sidebar-destination-{label}')
            record(f'open sidebar destination {label}','mouse click left navigation destination',evidence)
        key(wid,'ctrl+h')
        for label,y in [('liked-songs',366),('discover-weekly',414),('late-night-focus',462),('sunday-morning',510),('running-2026',558),('release-radar',606),('berlin-nights',654),('morning-commute',702)]:
            click(wid,100,y)
            evidence=shot(wid,f'sidebar-playlist-{label}')
            record(f'open sidebar playlist {label}','mouse click dense playlist collection row',evidence)
            key(wid,'ctrl+h')
        move(wid,350,200)
        evidence=shot(wid,'home-quick-tile-hover-play')
        record('reveal quick-access tile hover playback control','mouse hover first horizontal quick tile',evidence)
        click(wid,1040,200)
        evidence=shot(wid,'home-quick-tile-open-playlist')
        record('open Late night focus Home quick-access tile','mouse click on the third horizontal quick tile matching the upstream public playlist reference',evidence)
        key(wid,'alt+Left')
        move(wid,360,570)
        evidence=shot(wid,'home-card-hover-play')
        record('reveal shelf card hover playback control','mouse hover first fixed-width shelf card',evidence)
        shift_wheel(wid,700,570,button=5,count=2)
        evidence=shot(wid,'home-shelf-shift-wheel-scrolled')
        record('scroll Home shelf horizontally with Shift+wheel','Shift+wheel-down twice over card shelf',evidence)
        drag(wid,700,570,820,570)
        evidence=shot(wid,'home-shelf-native-drag')
        record('drag Home shelf horizontally on a card surface','press card shelf then drag pointer right before release',evidence)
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
        quick_positions=[('liked-songs',438,201),('discover-weekly',760,201),('late-night-focus',1082,201),('sunday-morning',438,283),('running-2026',760,283),('release-radar',1082,283),('berlin-nights',438,365),('morning-commute',760,365)]
        for label,x,y in quick_positions:
            click(wid,x,y)
            evidence=shot(wid,f'quick-tile-open-{label}')
            record(f'open Home quick-access tile {label}','mouse click quick-access tile body',evidence)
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
        click(wid,1040,200)
        evidence=shot(wid,'light-quick-tile-open-playlist')
        record('open Late night focus Home quick-access tile in light theme','mouse click on the third horizontal quick tile while light theme active',evidence)
        key(wid,'alt+Left')
        # Restore dark for contrast-sensitive remaining captures.
        key(wid,'ctrl+k');type_text(wid,'theme');key(wid,'Return');time.sleep(.8)
        record('restore dark theme through palette','Ctrl+K, type theme, Enter',shot(wid,'dark-restored'))
        key(wid,'ctrl+k');type_text(wid,'language');key(wid,'Return');time.sleep(.8)
        evidence=shot(wid,'russian-home-after-palette-language')
        record('switch interface to Russian through palette','Ctrl+K, type language, Enter',evidence)
        key(wid,'ctrl+k');type_text(wid,'language');key(wid,'Return');time.sleep(.8)
        evidence=shot(wid,'english-restored-after-palette-language')
        record('restore English interface through palette','Ctrl+K, type language, Enter',evidence)
        # Main routes and overlays.
        for name,seq in [('search route','ctrl+f'),('library route','ctrl+shift+l'),('home route','ctrl+h'),('settings route','ctrl+comma'),('shortcut help','ctrl+slash')]:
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
        for name,seq in [('pause/play transport','space'),('mini player','ctrl+m'),('leave mini player','ctrl+m'),('fullscreen player','f'),('leave fullscreen player','f'),('mute toggle','m'),('shuffle toggle','s'),('repeat cycle','r'),('lyrics route','l'),('queue panel show','q'),('queue panel hide','q'),('sidebar hide','ctrl+b'),('sidebar show','ctrl+b'),('font zoom in','ctrl+equal'),('font zoom out','ctrl+minus'),('font zoom reset','ctrl+0'),('current artist route','ctrl+shift+a'),('current album route','ctrl+shift+b'),('back navigation','alt+Left'),('forward navigation','alt+Right'),('volume down','ctrl+Down'),('volume up','ctrl+Up'),('plain Shift seek backward','shift+Left'),('plain Shift seek forward','shift+Right'),('seek backward','ctrl+shift+Left'),('seek forward','ctrl+shift+Right'),('next track','ctrl+Right'),('previous track','ctrl+Left')]:
            if name == 'fullscreen player':resize(wid,1240,800)
            key(wid,seq)
            evidence=shot(wid,name.replace(' ','-').replace('/','-'))
            record(name,seq,evidence)
            if name == 'mini player':
                mini_actions=[
                    ('mini like off',414,414,'screenshot'),('mini like restored',414,414,'screenshot'),
                    ('mini copy link',497,414,'clipboard'),('mini add to queue',586,414,'screenshot'),
                    ('mini shuffle toggle',412,462,'screenshot'),('mini previous',477,462,'screenshot'),
                    ('mini play pause',543,462,'screenshot'),('mini play pause restore',543,462,'screenshot'),
                    ('mini next',610,462,'screenshot'),('mini repeat cycle',677,462,'screenshot'),
                    ('mini seek middle',650,508,'screenshot'),('mini mute on',401,552,'screenshot'),('mini mute off',401,552,'screenshot'),
                    ('mini volume low',560,552,'screenshot')]
                for action,x,y,kind in mini_actions:
                    click(wid,x,y)
                    if kind == 'clipboard':
                        ev=text_evidence('clipboard-mini-copy-link',clipboard_text())
                    else:
                        ev=shot(wid,action.replace(' ','-'))
                    record(action,'mouse click inside real mini player control surface',ev)
            if name == 'queue panel show':
                drag(wid,1120,326,1120,270)
                evidence=shot(wid,'queue-row-native-drag-reordered')
                record('drag queue row upward with custom pointer gesture','press second visible queue row, drag to first row position, release',evidence)
                for ix,y in enumerate((270,326,381,436,491,546,601,656),1):
                    click(wid,1233,y)
                    ev=shot(wid,f'queue-row-{ix}-play')
                    record(f'play queue row {ix}','mouse click Play in visible queue row',ev)
                click(wid,1100,270,button=3)
                ev=shot(wid,'queue-context-menu-opened')
                record('open queue row context menu','right click first visible next-up queue row',ev)
                click(wid,1050,557)
                ev=shot(wid,'queue-move-down-activated')
                record('move queue row down from context menu','mouse click Move down in queue',ev)
                click(wid,1100,326,button=3)
                click(wid,1051,612)
                ev=shot(wid,'queue-row-remove-activated')
                record('remove queue row from context menu','right click moved row then mouse click Remove from queue',ev)
            if name == 'fullscreen player':
                key(wid,'ctrl+k');type_text(wid,'theme');key(wid,'Return');time.sleep(.8)
                light_evidence=shot(wid,'light-fullscreen-player')
                record('fullscreen player in light theme','Ctrl+K, type theme, Enter while fullscreen',light_evidence)
                key(wid,'ctrl+k');type_text(wid,'theme');key(wid,'Return');time.sleep(.8)
                record('restore fullscreen player dark theme','Ctrl+K, type theme, Enter while fullscreen',shot(wid,'fullscreen-dark-restored'))
            if name == 'leave fullscreen player':resize(wid,1280,800)
        # Direct playback-bar pointer controls complement the keyboard shortcut sweep.
        key(wid,'ctrl+h')
        playback_mouse=[
            ('mouse current like off',462,745),('mouse current like restored',462,745),
            ('mouse shuffle on',514,745),('mouse shuffle off',514,745),
            ('mouse previous',580,745),('mouse pause',646,745),('mouse play',646,745),('mouse next',722,745),
            ('mouse repeat cycle first',793,745),('mouse repeat cycle second',793,745),('mouse repeat cycle third',793,745),
            ('mouse seek early',450,779),('mouse seek middle',650,779),
            ('mouse mute on',1122,745),('mouse mute off',1122,745),('mouse volume reduced',1160,746),('mouse volume increased',1200,746)]
        for action,x,y in playback_mouse:
            click(wid,x,y)
            evidence=shot(wid,action.replace(' ','-'))
            record(action,'mouse click or drag-equivalent click in bottom playback bar',evidence)
        # Exercise vertical scrolling in the primary Home scroll surface, then restore it.
        click(wid,700,500,button=5)
        evidence=shot(wid,'home-main-scroll-down')
        record('scroll Home main content down','one mouse wheel-down event over the primary content surface',evidence)
        click(wid,700,500,button=4)
        evidence=shot(wid,'home-main-scroll-restored')
        record('restore Home main scroll position','one mouse wheel-up event over the primary content surface',evidence)
        # Exercise Library tabs, sorting, pinning and slash-folder creation before the edit flow.
        key(wid,'ctrl+shift+l')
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
        key(wid,'ctrl+l')
        evidence=shot(wid,'shortcut-liked-songs-route')
        record('open Liked Songs with upstream Ctrl+L chord','Ctrl+L',evidence)
        key(wid,'ctrl+shift+l')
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
        time.sleep(.7)
        evidence=shot(wid,'playlist-edit-saved')
        record('save offline playlist details','mouse click Save details',evidence)
        # Search filtering, empty/error-style states, non-ASCII input and playlist batch mutation.
        key(wid,'ctrl+f')
        type_text(wid,'bonobo')
        evidence=shot(wid,'search-query-bonobo')
        record('type ASCII search query','Ctrl+F then type bonobo',evidence)
        key(wid,'ctrl+a');type_text(wid,'zzzz')
        evidence=shot(wid,'search-empty-results')
        record('type empty-result search query','Ctrl+A then type zzzz',evidence)
        key(wid,'ctrl+a');type_text(wid,'чарт')
        evidence=shot(wid,'search-cyrillic-query')
        record('type Cyrillic search query','Ctrl+A then type чарт with delayed xdotool input',evidence)
        key(wid,'ctrl+a');key(wid,'Backspace')
        evidence=shot(wid,'search-query-cleared')
        record('clear search query','Ctrl+A then Backspace',evidence)
        type_text(wid,'bonobo')
        click(wid,1129,230)
        click(wid,1129,337)
        evidence=shot(wid,'search-batch-selected')
        record('select two search result rows for batch playlist mutation','click first and second row selection checkboxes',evidence)
        click(wid,494,121)
        evidence=shot(wid,'batch-add-selected-to-playlist')
        record('batch add selected search rows to selected playlist','click + Playlist in batch action bar',evidence)
        click(wid,1129,274)
        click(wid,565,121)
        evidence=shot(wid,'batch-remove-selected-from-playlist')
        record('batch remove selected search row from selected playlist','reselect first row then click − Playlist in batch action bar',evidence)
        click(wid,494,121)
        evidence=shot(wid,'batch-readd-selected-to-playlist')
        record('batch re-add selected search row to selected playlist','click + Playlist after removal so reorder evidence has two rows',evidence)
        click(wid,695,121)
        time.sleep(.5)
        evidence=shot(wid,'batch-clear-after-playlist-add')
        record('clear selection after batch playlist add','click Clear selection in batch action bar',evidence)
        click(wid,100,637)
        time.sleep(.6)
        evidence=shot(wid,'playlist-after-batch-add')
        record('open mutated local playlist from sidebar folder','mouse click local playlist sidebar row',evidence)
        click(wid,100,597)
        evidence=shot(wid,'sidebar-folder-collapsed')
        record('collapse sidebar playlist folder','mouse click Parity folder header',evidence)
        click(wid,100,597)
        evidence=shot(wid,'sidebar-folder-expanded')
        record('expand sidebar playlist folder','mouse click collapsed Parity folder header',evidence)
        click(wid,100,637)
        time.sleep(.5)
        # Editable playlist row controls: reorder in both directions, then remove one row.
        drag(wid,700,607,700,545)
        evidence=shot(wid,'playlist-row-native-drag-up')
        record('drag editable playlist row upward with custom pointer gesture','press second editable playlist row, drag to first row position, release',evidence)
        drag(wid,700,545,700,607)
        evidence=shot(wid,'playlist-row-native-drag-restored')
        record('drag editable playlist row back down with custom pointer gesture','press first editable playlist row, drag to second row position, release',evidence)
        click(wid,909,607)
        evidence=shot(wid,'playlist-move-second-up')
        record('move second playlist row up','click up arrow on second editable playlist row',evidence)
        click(wid,950,545)
        evidence=shot(wid,'playlist-move-first-down')
        record('move first playlist row down','click down arrow on first editable playlist row',evidence)
        click(wid,991,607)
        evidence=shot(wid,'playlist-remove-second-row')
        record('remove second playlist row','click remove control on second editable playlist row',evidence)
        # Album/artist/podcast object actions and device switching.
        key(wid,'ctrl+shift+b')
        click(wid,625,270)
        evidence=shot(wid,'album-save-toggled')
        record('toggle album saved state','Ctrl+Shift+B then click Saved/Save album control',evidence)
        key(wid,'ctrl+shift+a')
        click(wid,518,279)
        evidence=shot(wid,'artist-follow-toggled')
        record('toggle artist following state','Ctrl+Shift+A then click Following/Follow control',evidence)
        key(wid,'ctrl+shift+l')
        click(wid,612,216)
        click(wid,365,420)
        time.sleep(.6)
        evidence=shot(wid,'podcast-show-opened')
        record('open saved podcast show','Library Podcasts tab then click Compiler Notes card',evidence)
        click(wid,520,280)
        evidence=shot(wid,'podcast-save-toggled')
        record('toggle podcast saved state','click Saved/Save show control',evidence)
        click(wid,945,430)
        evidence=shot(wid,'podcast-episode-queued')
        record('queue first visible podcast episode','click episode add-to-queue control',evidence)
        click(wid,80,236)
        click(wid,1215,299)
        evidence=shot(wid,'device-pixel-selected')
        record('switch playback device to Pixel phone','click Use on Pixel phone row',evidence)
        click(wid,1215,375)
        evidence=shot(wid,'device-speaker-selected')
        record('switch playback device to living room speaker','click Use on living room speaker row',evidence)
        click(wid,1215,223)
        evidence=shot(wid,'device-computer-restored')
        record('restore playback device to this computer','click Use on This computer row',evidence)
        # Account validation and clipboard behavior in Settings. No real client ID or account is used.
        key(wid,'ctrl+comma')
        click(wid,367,300)
        evidence=text_evidence('clipboard-redirect-uri',clipboard_text())
        record('copy redirect URI','click Copy redirect URI then inspect xclip clipboard',evidence)
        click(wid,600,373)
        type_text(wid,'bad')
        click(wid,375,423)
        evidence=shot(wid,'settings-invalid-client-validation')
        record('reject malformed Spotify client ID','type bad then click Connect Spotify',evidence)
        click(wid,512,423)
        evidence=shot(wid,'settings-disconnect-demo')
        record('activate disconnect control in demo state','click Disconnect without a live account',evidence)
        key(wid,'ctrl+h')
        # Queue tabs and destructive clear are real state transitions, then the panel is hidden again.
        key(wid,'q')
        click(wid,1085,105)
        evidence=shot(wid,'queue-recent-tab')
        record('open Recent queue history tab','mouse click Recent in queue panel',evidence)
        click(wid,965,105)
        evidence=shot(wid,'queue-tab-restored')
        record('restore Queue tab','mouse click Queue in queue panel',evidence)
        drag(wid,915,420,850,420)
        evidence=shot(wid,'queue-panel-resized-wider')
        record('resize queue panel wider with left drag grip','press five-pixel queue resize grip then drag left',evidence)
        click(wid,1085,34)
        evidence=shot(wid,'queue-saved-as-playlist')
        record('save queue as local playlist','mouse click Save queue as playlist in queue panel',evidence)
        key(wid,'ctrl+h')
        click(wid,1170,34)
        evidence=shot(wid,'queue-clear-clicked')
        record('clear local queue through queue panel','mouse click Clear in queue panel',evidence)
        key(wid,'q')
        # Pointer interactions on a track row: row positions are approximate but deterministic at 1280x800 fixture layout.
        key(wid,'ctrl+shift+b')
        click(wid,700,345)
        evidence=shot(wid,'row-plain-click-selected')
        record('plain-select first album row through custom row pointer state machine','left click first visible album row body',evidence)
        click(wid,700,453,extra='ctrl')
        evidence=shot(wid,'row-ctrl-toggle-second-row')
        record('Ctrl-toggle second album row selection','Ctrl+left click second visible album row body',evidence)
        click(wid,700,453,extra='ctrl')
        evidence=shot(wid,'row-ctrl-toggle-cleared')
        record('clear Ctrl-toggled second row selection','Ctrl+left click second row again',evidence)
        click(wid,700,398)
        evidence=shot(wid,'row-plain-anchor-restored')
        record('restore first row as plain range anchor','left click first visible album row body again after the batch bar shifts row geometry',evidence)
        click(wid,700,453,extra='Shift_L')
        evidence=shot(wid,'row-shift-range-selected')
        record('extend selection with Shift range','Shift+left click second row after plain anchor selection',evidence)
        double_click(wid,700,398)
        evidence=shot(wid,'row-double-click-played')
        record('play first album row with double click','two rapid left clicks on first visible album row body',evidence)
        click(wid,640,398,button=3)
        evidence=shot(wid,'anchored-track-context-menu')
        record('open anchored track context menu','right click first visible track row',evidence)
        click(wid,704,526)
        evidence=shot(wid,'context-play-next-activated')
        record('activate Play next from anchored context menu','mouse click Play next menu action',evidence)
        for menu_action,y in [('copy-title',644),('copy-artists',682),('copy-link',720)]:
            click(wid,640,398,button=3)
            click(wid,704,y)
            evidence=text_evidence(f'clipboard-track-{menu_action}',clipboard_text())
            record(f'context menu {menu_action.replace("-"," ")}','right click row then click menu action; verify xclip clipboard',evidence)
        click(wid,640,398,button=3)
        click(wid,704,409)
        evidence=shot(wid,'lateral-playlist-submenu-open')
        record('open lateral Add to playlist cascade','right click row then click Add to playlist; capture separate submenu panel',evidence)
        type_text(wid,'morning')
        evidence=shot(wid,'lateral-playlist-submenu-filtered')
        record('filter lateral playlist cascade from keyboard','type morning into automatically focused Filter playlists field',evidence)
        key(wid,'Return')
        evidence=shot(wid,'lateral-playlist-keyboard-activated')
        record('activate filtered playlist target with keyboard Enter','press Enter with highlighted Morning commute submenu row',evidence)
        click(wid,640,398,button=3)
        shift_tab(wid)
        evidence=shot(wid,'modal-focus-trap-wraps-to-last')
        record('wrap modal Shift+Tab focus to last menu control','open track menu with initial Play focus then press Shift+Tab; focus stays inside the modal instead of reaching base UI',evidence)
        key(wid,'Tab')
        evidence=shot(wid,'modal-focus-trap-returns-first')
        record('return modal Tab focus to first menu control','press Tab after reverse wrap; focus returns toward Play inside the modal trap',evidence)
        key(wid,'ctrl+h')
        evidence=shot(wid,'modal-focus-trap-blocks-navigation')
        record('verify modal focus barrier blocks base navigation chord','open track menu then press Ctrl+H; menu remains instead of navigating Home',evidence)
        key(wid,'Escape')
        key(wid,'ctrl+k')
        shift_tab(wid)
        evidence=shot(wid,'palette-focus-trap-wraps-to-last')
        record('wrap command palette Shift+Tab focus to last action','open palette with field focus then press Shift+Tab; focus remains inside the palette action list',evidence)
        key(wid,'Tab')
        evidence=shot(wid,'palette-focus-trap-returns-field')
        record('return command palette Tab focus to query field','press Tab after reverse wrap; focus returns toward the palette query field',evidence)
        shift_tab(wid)
        key(wid,'Return')
        evidence=shot(wid,'palette-focused-last-action-activated')
        record('activate keyboard-focused final palette action','press Shift+Tab again then Enter; the wrapped Open shortcut help row itself activates instead of the first typeahead result',evidence)
        key(wid,'Escape')
        click(wid,1227,398)
        evidence=shot(wid,'row-direct-menu-opened')
        record('open track menu from direct row ellipsis icon','hover first row trailing controls then click ellipsis menu icon',evidence)
        key(wid,'Escape')
        click(wid,1186,345)
        evidence=shot(wid,'multiselect-first-row')
        record('toggle multiselect on first row','click first visible row batch-selection checkbox before the batch bar shifts row geometry',evidence)
        click(wid,1186,453)
        evidence=shot(wid,'multiselect-second-row')
        record('extend multiselect to second row after batch bar appears','click second visible row batch-selection checkbox',evidence)
        click(wid,390,121)
        evidence=shot(wid,'batch-like-selected')
        record('apply like to selected rows','click Like selected in batch action bar',evidence)
        click(wid,512,121)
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
        record('attempt settings keyboard paging in native scroll surface','Ctrl+comma then PageDown x4; capture shows the current bounded toolkit focus behavior',evidence)
        for _ in range(8):click(wid,1200,650,button=5)
        evidence=shot(wid,'settings-feature-gates')
        record('continue settings scroll with mouse wheel','eight wheel-down events near the settings scroll edge',evidence)
        # Scroll back just enough to expose both the interface controls and playback gates, then
        # personally activate the new controls rather than relying only on unit coverage.
        for _ in range(2):click(wid,1200,650,button=4)
        evidence=shot(wid,'settings-interface-controls-visible')
        record('scroll settings interface controls into view','two wheel-up events after playback settings',evidence)
        for label in ['blue','purple','orange','spotify-green-restored']:
            click(wid,510,153)
            evidence=shot(wid,f'settings-accent-{label}')
            record(f'cycle custom accent to {label}','mouse click accent control in Settings interface section',evidence)
        click(wid,432,431)
        evidence=shot(wid,'settings-sidebar-order-moved-up')
        record('move Settings up in sidebar ordering','mouse click up arrow on Settings order row',evidence)
        click(wid,466,396)
        evidence=shot(wid,'settings-sidebar-order-restored')
        record('move Settings back down in sidebar ordering','mouse click down arrow on moved Settings order row',evidence)
        for label,x,y,restore_y in [
            ('autoplay-off',338,621,621),('autoplay-on',338,621,621),
            ('gapless-on',421,621,621),('gapless-off',421,621,621),
            ('normalize-on',512,621,621),('normalize-off',512,621,621),
            ('visualizer-off',376,662,662),('visualizer-on',376,662,662)]:
            click(wid,x,y)
            evidence=shot(wid,f'settings-{label}')
            record(f'toggle playback setting {label}','mouse click playback feature-gate control in Settings',evidence)
        # Restart against the same isolated config and verify the locally edited/pinned library survives.
        os.killpg(proc.pid,signal.SIGTERM)
        try:proc.wait(2)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid,signal.SIGKILL);proc.wait(2)
        record('restart native app with same isolated configuration','SIGTERM then relaunch deterministic binary','process-restart')
        proc=subprocess.Popen([str(BIN)],env=ENV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
        wid=find_window(proc.pid);activate(wid)
        key(wid,'ctrl+shift+l')
        evidence=shot(wid,'library-persistence-after-restart')
        record('verify local library persistence after restart','relaunch then Ctrl+Shift+L library inspection',evidence)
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
    subprocess.run([sys.executable,str(Path(__file__).with_name('build_upstream_comparison.py')),str(OUT)],check=True,stdout=subprocess.DEVNULL)
    subprocess.run([sys.executable,str(Path(__file__).with_name('build_visual_evidence.py')),str(OUT)],check=True,stdout=subprocess.DEVNULL)
    print(f'captured {len(log)} actions in {OUT}')

if __name__=='__main__':main()
