"""Experimental FIT monitoring export; no server upload or device impersonation."""
import csv, json, sqlite3, math, argparse
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from convert import Fit, fields, U,H,B,EN,ft,num,iso

def export(dbpath,out,zone=None):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    tz=ZoneInfo(zone) if zone else None
    db=sqlite3.connect(dbpath)
    steps=defaultdict(lambda:defaultdict(float)); hr=defaultdict(list); offsets={}; daily=defaultdict(float)
    def local(t,xml):
        import xml.etree.ElementTree as E
        if tz: return datetime.fromtimestamp(t,tz)
        a=E.fromstring(xml).get('startDate'); return datetime.fromtimestamp(t,datetime.fromisoformat(a).tzinfo or timezone.utc)
    def key(t,x):
        d=local(t,x); day=d.date().isoformat(); offsets[(day,int(t))]=int(d.utcoffset().total_seconds()); return day
    # Allocate interval counts across UTC minute bins; overlapping sources use maximum, not sum.
    for s,e,source,v,x in db.execute("select distinct start,end,source,value,xml from records where type='HKQuantityTypeIdentifierStepCount'"):
        v=num(v)
        if v is None or v<0 or e<s or e-s>86400: continue
        if e==s: e=s+1
        t=math.floor(s/60)*60
        while t<e:
            n=v*max(0,min(e,t+60)-max(s,t))/(e-s); day=key(t,x); steps[(day,t)][source or 'unknown']+=n; t+=60
    for s,v,x in db.execute("select start,value,xml from records where type='HKQuantityTypeIdentifierHeartRate' order by start"):
        v=num(v)
        if v is not None and 0<v<255:
            t=int(s); hr[(key(t,x),t)].append(v)
    days=defaultdict(dict)
    for (day,t),sources in steps.items(): days[day].setdefault(t,{})['steps']=max(sources.values())
    for (day,t),values in hr.items(): days[day].setdefault(t,{})['hr']=round(sum(values)/len(values))
    with (out/'daily_steps.csv').open('w',newline='',encoding='utf-8-sig') as file:
        w=csv.writer(file); w.writerow(['local_date','estimated_steps'])
        for day,rows in sorted(days.items()):
            total=sum(r.get('steps',0) for r in rows.values()); w.writerow([day,round(total)])
            f=Fit(); first=min(rows); f.msg(0,0,fields((0,EN),(4,U)),[15,ft(first)])
            # monitoring message 55: cycles scaled by 2, walking cycles = steps/2.
            # Therefore raw cycles equals cumulative steps. activity_type walking=6.
            running=0.; prev=None
            for t,r in sorted(rows.items()):
                if t<631065600: continue
                if 'steps' in r:
                    running+=r['steps']; f.msg(1,55,fields((253,U),(11,U),(5,EN),(3,U)),[ft(t),ft(t)+offsets[(day,t)],6,round(running)])
                if 'hr' in r: f.msg(2,55,fields((253,U),(11,U),(27,B)),[ft(t),ft(t)+offsets[(day,t)],r['hr']])
            f.save(out/(day+'.fit'))
    types={'daily_heart_rate':'HKQuantityTypeIdentifierHeartRate','resting_heart_rate':'HKQuantityTypeIdentifierRestingHeartRate','hrv':'HKQuantityTypeIdentifierHeartRateVariabilitySDNN','sleep':'HKCategoryTypeIdentifierSleepAnalysis','oxygen':'HKQuantityTypeIdentifierOxygenSaturation','distance':'HKQuantityTypeIdentifierDistanceWalkingRunning','active_energy':'HKQuantityTypeIdentifierActiveEnergyBurned','weight':'HKQuantityTypeIdentifierBodyMass'}
    for name,k in types.items():
        with (out/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as file:
            w=csv.writer(file); w.writerow(['start_utc','end_utc','source','value','unit']); w.writerows((iso(s),iso(e),a,v,u) for s,e,a,v,u in db.execute('select start,end,source,value,unit from records where type=? order by start',(k,)))
    db.close(); (out/'report.json').write_text(json.dumps({'days':len(days),'experimental':True,'steps_method':'minute allocation; maximum across source names; not Apple official totals','fit_metrics':['steps','heart_rate'],'other_metrics':'CSV only'},indent=2)); print('Wellness days:',len(days))
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('database',nargs='?'); p.add_argument('output',nargs='?'); p.add_argument('--timezone'); a=p.parse_args()
    if not a.database:
        from tkinter import Tk,filedialog
        root=Tk(); root.withdraw(); a.database=filedialog.askopenfilename(title='Select archive/health.sqlite'); root.destroy()
    if a.database: export(a.database,a.output or Path(a.database).parent.parent/'wellness',a.timezone)
