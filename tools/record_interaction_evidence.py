#!/usr/bin/env python3
"""Record a short real native X11 interaction video for the synthetic fixture.

The recording is supplemental evidence for focus trapping, shelf motion and queue
interaction. It uses no Spotify account, network media, protected artwork or audio.
"""
import json, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BIN=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'build/spotiblood-release').resolve()
OUT=Path(sys.argv[2] if len(sys.argv)>2 else ROOT/'docs/manual-close').resolve()
CONFIG='/tmp/spotiblood-record-config'
ENV=dict(os.environ,DISPLAY=os.environ.get('DISPLAY',':0'),XDG_CONFIG_HOME=CONFIG)
ORIGIN=(80,131)

def run(args,check=False):
    return subprocess.run(args,env=ENV,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,check=check)

def find_window(pid):
    for _ in range(150):
        p=run(['wmctrl','-l','-p'])
        for line in p.stdout.splitlines():
            parts=line.split()
            if len(parts)>=3 and parts[2]==str(pid):return int(parts[0],16)
        time.sleep(.03)
    raise RuntimeError('window not found')

def geom(wid):
    p=run(['xdotool','getwindowgeometry',str(wid)],check=True).stdout.splitlines()
    pos=next(x for x in p if 'Position:' in x)
    xy=pos.split('Position:')[1].split('(')[0].strip().split(',')
    return int(xy[0]),int(xy[1])

def key(wid,seq):
    run(['xdotool','key','--window',str(wid),seq]);time.sleep(.35)

def shift_tab(wid):
    run(['xdotool','keydown','Shift_L']);time.sleep(.14)
    run(['xdotool','key','Tab']);time.sleep(.08)
    run(['xdotool','keyup','Shift_L']);time.sleep(.45)

def click(wid,x,y,button=1):
    run(['xdotool','mousemove',str(ORIGIN[0]+x),str(ORIGIN[1]+y),'click',str(button)]);time.sleep(.5)

def shift_wheel(x,y,count=2):
    run(['xdotool','mousemove',str(ORIGIN[0]+x),str(ORIGIN[1]+y)])
    run(['xdotool','keydown','Shift_L']);time.sleep(.14)
    for _ in range(count):
        run(['xdotool','click','5']);time.sleep(.06)
    run(['xdotool','keyup','Shift_L']);time.sleep(.7)

def drag(x,y,x2,y2):
    run(['xdotool','mousemove',str(ORIGIN[0]+x),str(ORIGIN[1]+y),'mousedown','1']);time.sleep(.1)
    for i in range(1,8):
        xx=x+(x2-x)*i/7;yy=y+(y2-y)*i/7
        run(['xdotool','mousemove',str(ORIGIN[0]+int(xx)),str(ORIGIN[1]+int(yy))]);time.sleep(.04)
    run(['xdotool','mouseup','1']);time.sleep(.7)

def main():
    global ORIGIN
    if shutil.which('ffmpeg') is None:raise SystemExit('ffmpeg is required for video evidence')
    OUT.mkdir(parents=True,exist_ok=True)
    shutil.rmtree(CONFIG,ignore_errors=True)
    video=OUT/'interaction-evidence.mp4'
    actions=[]
    app=subprocess.Popen([str(BIN)],env=ENV,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
    ff=None
    try:
        wid=find_window(app.pid)
        run(['wmctrl','-i','-r',str(wid),'-e','0,80,70,1280,800'])
        run(['xdotool','windowactivate',str(wid)])
        time.sleep(1.0)
        ORIGIN=geom(wid)
        ff=subprocess.Popen([
            'ffmpeg','-hide_banner','-loglevel','error','-y',
            '-f','x11grab','-framerate','12','-video_size','1500x950','-i',ENV['DISPLAY']+'+0,60',
            '-vf','scale=1200:760','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','28',str(video)
        ],env=ENV,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        time.sleep(.8)
        def mark(name):
            actions.append({'time':time.time(),'action':name})
        key(wid,'ctrl+k');mark('open command palette')
        shift_tab(wid)
        key(wid,'Tab');mark('Shift+Tab and Tab cycle focus inside palette')
        shift_tab(wid)
        key(wid,'Return');mark('Enter activates the keyboard-focused final palette action')
        key(wid,'Escape');mark('close the activated shortcut-help overlay')
        shift_wheel(700,570);mark('Shift+wheel scrolls Home shelf horizontally')
        drag(700,570,820,570);mark('direct pointer drag scrolls Home shelf')
        key(wid,'q');mark('open queue panel')
        drag(915,420,850,420);mark('drag queue resize grip wider')
        key(wid,'q');mark('close queue panel')
        time.sleep(.8)
    finally:
        if ff is not None:
            try:
                ff.communicate(b'q',timeout=4)
            except Exception:
                ff.terminate()
                try:ff.wait(2)
                except subprocess.TimeoutExpired:ff.kill();ff.wait(2)
        app.terminate()
        try:app.wait(2)
        except subprocess.TimeoutExpired:app.kill();app.wait(2)
    payload={'video':video.name,'binary_sha256':run(['sha256sum',str(BIN)],check=True).stdout.split()[0],'actions':actions,'note':'real X11 input plus x11grab screen recording of synthetic fixture UI; palette focus traversal/activation, shelf scrolling/dragging and queue resizing are shown continuously, while modal focus evidence is captured as deterministic still screenshots; no protected media or account'}
    (OUT/'interaction-evidence.json').write_text(json.dumps(payload,indent=2)+'\n')
    print(video)
if __name__=='__main__':main()
