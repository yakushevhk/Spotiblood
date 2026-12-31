#!/usr/bin/env python3
"""Measure the virtualized large-queue path with deterministic synthetic tracks."""
import importlib.util, json, os, time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('pm',root/'tools'/'perf_measure.py')
pm=importlib.util.module_from_spec(spec); spec.loader.exec_module(pm)

def write_config(count):
    base=Path(f'/tmp/spotiblood-largequeue-{count}')
    cfg=base/'spotiblood';cfg.mkdir(parents=True,exist_ok=True)
    rows=[]
    for i in range(count):
        rows.append({'id':f'synthetic-{i}','uri':f'synthetic:track:{i}','name':f'Synthetic row {i}','artists':'Synthetic Fixture','album':'Large Queue','duration_ms':180000,'liked':False,'explicit':False,'cover':0x1ed760,'cover_url':''})
    (cfg/'queue.json').write_text(json.dumps({'queue':rows,'queue_sources':['large-queue-stress']*count,'queue_history':[]}))
    (cfg/'ui-prefs.json').write_text(json.dumps({'light_theme':False,'russian':False,'font_zoom':1.0,'accent_choice':0,'sidebar_hidden':False,'queue_hidden':False,'queue_tab':0,'sidebar_order':0,'autoplay':True,'gapless':False,'normalize_volume':False,'visualizer_enabled':True}))
    return str(base)

def geom(wid):
    out=pm.sh(f'xdotool getwindowgeometry {wid}').stdout.splitlines()
    pos=next(x for x in out if 'Position:' in x).split('Position:')[1].split('(')[0].strip().split(',')
    geo=next(x for x in out if 'Geometry:' in x).split('Geometry:')[1].strip().split('x')
    return int(pos[0]),int(pos[1]),int(geo[0]),int(geo[1])

def measure(count):
    config=write_config(count)
    os.environ['SPOTIBLOOD_PERF_CONFIG_HOME']=config
    t_launch=time.perf_counter();p=pm.launch()
    wid=''
    while time.perf_counter()-t_launch < 15:
        wid=pm.window_id(p.pid)
        if wid:break
        time.sleep(.02)
    launch_ms=(time.perf_counter()-t_launch)*1000
    if not wid:
        pm.stop(p);return {'rows':count,'error':'window did not appear','launch_ms':launch_ms}
    time.sleep(1.0)
    pm.sh(f'xdotool windowactivate {wid}')
    time.sleep(.3)
    gx,gy,w,h=geom(wid);x=gx+w-90;y=gy+h//2
    pm.sh(f'xdotool mousemove {x} {y}')
    # Warm text/layout caches first, then measure a second identical batch. Comparing
    # the post-warmup batch prevents one-time cache allocation from masquerading as a leak.
    for i in range(120):pm.sh(f'xdotool click {5 if i%2==0 else 4}')
    time.sleep(1.0)
    warmup_end=pm.stat(p.pid)
    start=warmup_end;t0=time.perf_counter()
    # 120 alternating wheel clicks exercise both directions through the on_input -> QueueScroll -> VList path.
    for i in range(120):pm.sh(f'xdotool click {5 if i%2==0 else 4}')
    time.sleep(1.0)
    end=pm.stat(p.pid);wall=time.perf_counter()-t0
    shot=root/'docs'/'raw'/f'large-queue-{count}.png'
    pm.sh(f'import -window {wid} {shot}')
    alive=p.poll() is None
    hz=int(os.sysconf('SC_CLK_TCK'))
    result={'rows':count,'launch_ms':launch_ms,'window':bool(wid),'process_alive':alive,'wall_s':wall,'cpu_seconds':((end or {}).get('cpu_ticks',0)-(start or {}).get('cpu_ticks',0))/hz,'warmup_end':warmup_end,'start':start,'end':end,'screenshot':str(shot.relative_to(root)),'note':'240 real X11 wheel events total: 120 cache-warming events plus 120 measured post-warmup events against the virtualized >=1000-row queue path; synthetic duplicate metadata only'}
    pm.stop(p)
    return result

def main():
    out=root/'docs'/'raw'/f'perf-large-queue-{int(time.time())}.json'
    rows=[]
    for count in (10000,50000):
        print('measuring',count)
        rows.append(measure(count))
    out.write_text(json.dumps({'started_unix':time.time(),'results':rows},indent=2))
    print(out)
if __name__=='__main__':main()
