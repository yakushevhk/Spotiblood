#!/usr/bin/env python3
"""Aggregate resident memory by mapping for running Spotiblood soak processes."""
import json,re,subprocess,time,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
HEADER=re.compile(r'^[0-9a-f]+-[0-9a-f]+\s+\S{4}\s+')

def running_pids():
    out=subprocess.check_output(['sh','-c',"ps -eo pid=,cmd= | grep '/home/ubuntu/repos/Spotiblood/build/spotiblood-release' | grep -v grep"],text=True)
    rows=[]
    for line in out.splitlines():
        parts=line.strip().split(None,1)
        if len(parts)==2:rows.append(int(parts[0]))
    return sorted(rows)

def aggregate(pid):
    current=None;groups={};totals={'rss_kib':0,'pss_kib':0,'shared_clean_kib':0,'shared_dirty_kib':0,'private_clean_kib':0,'private_dirty_kib':0,'anonymous_kib':0}
    for line in open(f'/proc/{pid}/smaps',errors='ignore'):
        parts=line.split()
        if not parts:continue
        if HEADER.match(line):
            current=parts[5] if len(parts)>=6 else '[anonymous]'
            groups.setdefault(current,{'rss_kib':0,'pss_kib':0})
        elif current and parts[0] in ('Rss:','Pss:'):
            key='rss_kib' if parts[0]=='Rss:' else 'pss_kib'
            value=int(parts[1]);groups[current][key]+=value;totals[key]+=value
        elif current and parts[0] in ('Shared_Clean:','Shared_Dirty:','Private_Clean:','Private_Dirty:','Anonymous:'):
            totals[parts[0].rstrip(':').lower()+'_kib']+=int(parts[1])
    top=sorted((dict(region=key,**value) for key,value in groups.items()),key=lambda row:row['rss_kib'],reverse=True)[:20]
    return {'totals':totals,'top_regions_by_rss':top}

def main():
    pids=running_pids()
    if len(pids)<2:raise SystemExit('need the two concurrent final soak processes')
    rows=[]
    for index,pid in enumerate(pids):
        row=aggregate(pid);row.update({'process':'idle' if index==0 else 'active','pid':pid});rows.append(row)
    sha=sys.argv[1] if len(sys.argv)>1 else 'not recorded'
    data={'started_unix':time.time(),'binary_sha256':sha,'note':'Linux /proc/pid/smaps aggregation captured during the final concurrent active/idle soak; shared library RSS is not uniquely owned memory','processes':rows}
    out=ROOT/'docs/raw/memory-map-profile-final.json'
    out.write_text(json.dumps(data,indent=2)+'\n')
    print(out)
    for row in rows:print(row['process'],row['totals']['rss_kib'],row['totals']['pss_kib'],[(x['region'],x['rss_kib']) for x in row['top_regions_by_rss'][:5]])
if __name__=='__main__':main()
