import argparse,csv,json,math,sqlite3
from collections import defaultdict
from datetime import datetime,timezone,timedelta
from pathlib import Path
import xml.etree.ElementTree as ET

PREFIX='HKQuantityTypeIdentifier'
METRICS={'StepCount':('steps',{'count':1}), 'DistanceWalkingRunning':('distance',{'km':1,'m':.001,'mi':1.609344}), 'ActiveEnergyBurned':('active',{'kcal':1,'kJ':1/4.184}), 'BasalEnergyBurned':('basal',{'kcal':1,'kJ':1/4.184}), 'FlightsClimbed':('floors',{'count':1})}
BODY={'BodyMass':('weight',{'kg':1,'lb':.45359237,'g':.001}), 'BodyMassIndex':('bmi',{'count':1,'kg/m2':1,'kg/m^2':1}), 'BodyFatPercentage':('fat',{'%':100})}
HEADER='Date,Calories Burned,Steps,Distance,Floors,Minutes Sedentary,Minutes Lightly Active,Minutes Fairly Active,Minutes Very Active,Activity Calories'
def write(path,section,header,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        f.write(section+'\r\n'+header+'\r\n'); csv.writer(f,quoting=csv.QUOTE_ALL).writerows(rows)
def export(dbpath,out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(Path(dbpath).resolve().as_uri()+'?mode=ro',uri=True)
    daily=defaultdict(dict); body=defaultdict(dict); skipped=defaultdict(int)
    def records(kind,units):
        for s,e,source,v,u,x in db.execute('select start,end,source,value,unit,min(xml) from records where type=? group by start,end,source,value,unit order by start',(PREFIX+kind,)):
            try:
                v=float(v)*units[u]; tz=datetime.fromisoformat(ET.fromstring(x).get('startDate')).tzinfo
                if not math.isfinite(v) or v<0 or e<s or tz is None: raise ValueError()
            except (ValueError,TypeError,KeyError,ET.ParseError,AttributeError): skipped[kind]+=1; continue
            yield s,e,source or 'unknown',v,tz
    # One metric at a time; flush minute bins as chronological records advance.
    for kind,(metric,units) in METRICS.items():
        bins={}; totals=defaultdict(float)
        def flush(before):
            for k in list(bins):
                if k[0]<before:
                    sources=bins.pop(k); day,val=max(sources.values(),key=lambda x:x[1]); totals[day]+=val
        last=-math.inf
        for s,e,source,v,tz in records(kind,units):
            if s-last>=3600: flush(math.floor(s/60)*60); last=s
            if e-s>86400: skipped[kind]+=1; continue
            e=max(e,s+0.001); t=math.floor(s/60)*60
            while t<e:
                amount=v*max(0,min(e,t+60)-max(s,t))/(e-s)
                day=datetime.fromtimestamp(max(s,t),tz).date().isoformat()
                sources=bins.setdefault((t,),{}); old=sources.get(source,(day,0)); sources[source]=(day,old[1]+amount); t+=60
        flush(math.inf)
        for day,val in totals.items(): daily[day][metric]=val
    for kind,(metric,units) in BODY.items():
        for s,e,source,v,tz in records(kind,units):
            if metric=='fat' and v>100: skipped[kind]+=1; continue
            day=datetime.fromtimestamp(s,tz).date().isoformat(); body[day][metric]=v
    db.close()
    years=defaultdict(list); by=defaultdict(list)
    for day,d in sorted(daily.items()):
        active=d.get('active',0); total=active+d.get('basal',0) if 'basal' in d else 0
        years[day[:4]].append([day,round(total),round(d.get('steps',0)),f"{d.get('distance',0):.3f}",round(d.get('floors',0)),0,0,0,0,round(active)])
    for day,d in sorted(body.items()):
        if 'weight' in d: by[day[:4]].append([day,f"{d['weight']:.2f}",f"{d['bmi']:.2f}" if 'bmi' in d else '',f"{d['fat']:.2f}" if 'fat' in d else ''])
    for year,rows in years.items(): write(out/f'Activities_{year}.csv','Activities',HEADER,rows)
    for year,rows in by.items(): write(out/f'Body_{year}.csv','Body','Date,Weight,BMI,Fat',rows)
    candidates=[r for rows in years.values() for r in rows if r[2]>0]
    if candidates: write(out/'TEST_Activities.csv','Activities',HEADER,[candidates[0]])
    (out/'report.json').write_text(json.dumps({'activity_days':len(daily),'body_days_with_weight':sum(map(len,by.values())),'skipped_records':dict(skipped),'missing_fields':'Activity CSV uses required zero placeholders; intensity not inferred; body missing fields blank','dedup':'minute allocation, maximum across source names; approximate','days_without_basal':sum('basal' not in d for d in daily.values()),'server_tested':False},indent=2),encoding='utf-8')
    print('Activity days:',len(daily),'Output:',out)
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('database',nargs='?'); p.add_argument('output',nargs='?'); a=p.parse_args()
    if not a.database:
        from tkinter import Tk,filedialog
        root=Tk(); root.withdraw(); a.database=filedialog.askopenfilename(title='Select archive/health.sqlite',filetypes=[('SQLite','*.sqlite')]); root.destroy()
    if a.database: export(a.database,a.output or Path(a.database).parent.parent/'fitbit_import')
