import argparse, csv, json, math, sqlite3, struct, tempfile, zipfile, shutil, hashlib
from pathlib import Path
from datetime import datetime, timezone
import xml.etree.ElementTree as E

def dt(s):
    return datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(timezone.utc)
def ts(s): return dt(s).timestamp()
def iso(t): return datetime.fromtimestamp(t,timezone.utc).isoformat().replace('+00:00','Z')
def num(x):
    try:
        v=float(x); return v if math.isfinite(v) else None
    except (ValueError,TypeError): return None
def tag(e): return e.tag.split('}')[-1]
def meters(v,u): return v*{'km':1000,'mi':1609.344,'m':1,'yd':.9144}.get(u,0) if v is not None and u in ('km','mi','m','yd') else None
def hav(a,b):
    p,q=map(math.radians,(a[0],b[0])); d=math.radians(b[1]-a[1]); h=math.sin((q-p)/2)**2+math.cos(p)*math.cos(q)*math.sin(d/2)**2
    return 12742000*math.asin(min(1,math.sqrt(h)))
def route(path):
    points={}
    for e in E.parse(path).getroot().iter():
        if tag(e)!='trkpt': continue
        a,b=num(e.get('lat')),num(e.get('lon')); c={tag(x):x.text for x in e}
        if a is None or b is None or abs(a)>90 or abs(b)>180 or not c.get('time'): continue
        try: t=ts(c['time'])
        except ValueError: continue
        points[t]=(a,b,num(c.get('ele')))
    return points
# FIT protocol: little endian definitions and CRC16 (polynomial 0xA001).
def crc(data):
    c=0
    for b in data:
        c^=b
        for _ in range(8): c=(c>>1)^ (0xA001 if c&1 else 0)
    return c
class Fit:
    def __init__(self): self.b=bytearray(); self.defs={}
    def msg(self,local,globalid,fields,values):
        # fields: field number, struct format, FIT base type
        if local not in self.defs:
            self.defs[local]=fields; self.b+=struct.pack('<BBBHB',64|local,0,0,globalid,len(fields))
            for n,f,k in fields: self.b+=bytes((n,struct.calcsize('<'+f),k))
        self.b+=bytes([local])+struct.pack('<'+''.join(f for _,f,_ in fields),*values)
    def save(self,p):
        h=struct.pack('<BBHI4s',14,16,2100,len(self.b),b'.FIT'); h+=struct.pack('<H',crc(h)); data=h+self.b; p.write_bytes(data+struct.pack('<H',crc(data)))
U=( 'I',0x86); H=('H',0x84); B=('B',2); EN=('B',0); S=('i',0x85)
def fields(*args): return [(n,*typ) for n,typ in args]
def ft(t): return int(t)-631065600
def write_fit(p,start,end,duration,dist,cal,sport,sub,points):
    f=Fit(); f.msg(0,0,fields((0,EN),(1,H),(4,U)),[4,255,ft(start)])
    event=fields((253,U),(0,EN),(1,EN)); f.msg(1,21,event,[ft(start),0,0])
    rf=fields((253,U),(0,S),(1,S),(2,H),(3,B),(5,U),(4,B),(7,H))
    for t,v in points:
        gps,hr,d,cad,power=v; a,b,z=gps or (None,None,None)
        f.msg(2,20,rf,[ft(t),round(a*2**31/180) if a is not None else 2147483647, min(2147483646,round(b*2**31/180)) if b is not None else 2147483647, max(0,min(65534,round((z+500)*5))) if z is not None else 65535,hr or 255,round(d*100) if d is not None else 4294967295,cad if cad is not None else 255,power if power is not None else 65535])
    f.msg(1,21,event,[ft(end),0,4]); common=[ft(end),ft(start),round((end-start)*1000),round(duration*1000),round(dist*100) if dist is not None else 4294967295,cal if cal is not None else 65535]
    f.msg(3,19,fields((253,U),(2,U),(7,U),(8,U),(9,U),(11,H),(0,EN),(1,EN),(25,EN)),common+[9,1,sport])
    f.msg(4,18,fields((253,U),(2,U),(7,U),(8,U),(9,U),(11,H),(0,EN),(1,EN),(5,EN),(6,EN),(26,H),(25,H)),common+[8,1,sport,sub,1,0])
    f.msg(5,34,fields((253,U),(0,U),(1,H),(2,EN),(3,EN),(4,EN)),[ft(end),round(duration*1000),1,0,26,1]); f.save(p)
NS='http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2'; EXT='http://www.garmin.com/xmlschemas/ActivityExtension/v2'; E.register_namespace('',NS); E.register_namespace('ae',EXT)
def add(e,k,v=None,ns=NS,**attrs):
    x=E.SubElement(e,'{'+ns+'}'+k,attrs); x.text=None if v is None else str(v); return x
def write_tcx(p,start,end,duration,dist,cal,sport,points):
    root=E.Element('{'+NS+'}TrainingCenterDatabase'); a=add(add(root,'Activities'),'Activity',Sport={1:'Running',2:'Biking'}.get(sport,'Other')); add(a,'Id',iso(start)); lap=add(a,'Lap',StartTime=iso(start)); add(lap,'TotalTimeSeconds',duration); add(lap,'DistanceMeters',dist or 0); add(lap,'Calories',cal or 0); add(lap,'Intensity','Active'); add(lap,'TriggerMethod','Manual'); tr=add(lap,'Track')
    for t,(gps,hr,d,cad,power) in points:
        x=add(tr,'Trackpoint'); add(x,'Time',iso(t))
        if gps:
            pos=add(x,'Position'); add(pos,'LatitudeDegrees',gps[0]); add(pos,'LongitudeDegrees',gps[1]);
            if gps[2] is not None: add(x,'AltitudeMeters',gps[2])
        if d is not None: add(x,'DistanceMeters',round(d,2))
        if hr: add(add(x,'HeartRateBpm'),'Value',hr)
        if cad is not None and sport==2: add(x,'Cadence',cad)
        if power is not None or (cad is not None and sport==1):
            ext=add(add(x,'Extensions'),'TPX',ns=EXT)
            if cad is not None and sport==1: add(ext,'RunCadence',cad,ns=EXT)
            if power is not None: add(ext,'Watts',power,ns=EXT)
    E.ElementTree(root).write(p,encoding='utf-8',xml_declaration=True)
SPORT={'Running':(1,0),'Cycling':(2,0),'Walking':(11,0),'Hiking':(17,0),'Swimming':(5,0),'TraditionalStrengthTraining':(10,20),'FunctionalStrengthTraining':(10,20),'Yoga':(10,43),'Rowing':(15,0),'Elliptical':(4,15),'DownhillSkiing':(13,0),'CrossCountrySkiing':(12,0),'Tennis':(33,0)}
MET={'HKQuantityTypeIdentifierHeartRate':'hr','HKQuantityTypeIdentifierCyclingCadence':'cad','HKQuantityTypeIdentifierCyclingPower':'power','HKQuantityTypeIdentifierRunningPower':'power'}
def find_health_xml(src):
    candidates=sorted((p for p in src.rglob('*') if p.is_file() and p.suffix.lower()=='.xml'), key=lambda p:(p.name.lower()!='export.xml',str(p)))
    matches=[]
    for p in candidates:
        try:
            with p.open('rb') as f:
                _, root=next(E.iterparse(f,events=('start',)))
                if tag(root)=='HealthData': matches.append(p)
        except (E.ParseError,OSError,StopIteration): pass
    if not matches:
        names=', '.join(str(p.relative_to(src)) for p in candidates[:20]) or '(none)'
        raise ValueError(f'No Apple Health XML with HealthData root found in {src}. XML files: {names}. Select the original Apple Health export ZIP or its extracted folder.')
    if len(matches)>1:
        raise ValueError('Multiple Apple Health exports found. Select one export folder: '+ '; '.join(str(p) for p in matches))
    return matches[0]

def run(src,out):
    xml=find_health_xml(src)
    print('Apple Health XML:',xml)
    out.mkdir(parents=True,exist_ok=False); (out/'fit').mkdir(); (out/'tcx').mkdir(); (out/'archive').mkdir()
    shutil.copytree(xml.parent,out/'archive'/'original')
    db=sqlite3.connect(out/'archive'/'health.sqlite'); db.execute('create table records(type text, start real, end real, source text, value text, unit text, xml text)'); workouts=[]; issues=[]
    # Keep nested XML intact until its top-level owner has been processed.
    # Record elements can occur inside Correlation and other containers.
    stack=[]
    for event,e in E.iterparse(xml,events=('start','end')):
        if event=='start':
            stack.append(e)
            continue
        k=tag(e)
        if k=='Record':
            a=e.attrib
            try: db.execute('insert into records values(?,?,?,?,?,?,?)',(a.get('type'),ts(a['startDate']),ts(a['endDate']),a.get('sourceName'),a.get('value'),a.get('unit'),E.tostring(e,encoding='unicode')))
            except (ValueError,KeyError) as ex: issues.append(str(ex))
        elif k=='Workout':
            workouts.append(E.fromstring(E.tostring(e)))
        # Only detach completed direct children of HealthData. This bounds
        # parser memory without deleting metadata from enclosing elements.
        if len(stack)==2:
            stack[-2].remove(e)
            e.clear()
        stack.pop()
    db.execute('create index rec_idx on records(type,start)'); db.commit()
    with (out/'archive'/'records.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['type','start_utc','end_utc','source','value','unit']); w.writerows((k,iso(s),iso(t),a,v,u) for k,s,t,a,v,u in db.execute('select type,start,end,source,value,unit from records'))
    gpx=[p for p in xml.parent.rglob('*') if p.is_file() and p.suffix.lower()=='.gpx']; routes={}; used=set(); report=[]; seen=set()
    for path in gpx:
        try: routes[path]=route(path)
        except Exception as ex: issues.append(f'{path.name}: {ex}')
    for i,e in enumerate(workouts):
        a=e.attrib; row={'index':i,'type':a.get('workoutActivityType'),'status':'failed'}; report.append(row)
        try:
            s,t=ts(a['startDate']),ts(a['endDate']); typ=a['workoutActivityType'].removeprefix('HKWorkoutActivityType'); key=(s,t,typ)
            if key in seen: row['status']='duplicate'; continue
            if t<=s or s<631065600: raise ValueError('invalid time')
            dur=num(a.get('duration')); dur=dur*{'min':60,'s':1,'h':3600}.get(a.get('durationUnit'),60) if dur is not None else t-s; dur=max(0,min(t-s,dur)); dist=meters(num(a.get('totalDistance')),a.get('totalDistanceUnit')); cal=num(a.get('totalEnergyBurned')) if a.get('totalEnergyBurnedUnit')=='kcal' else None
            for x in e.iter():
                if tag(x)=='WorkoutStatistics':
                    k=x.get('type',''); v=num(x.get('sum')); u=x.get('unit');
                    if 'Distance' in k and dist is None: dist=meters(v,u)
                    if 'ActiveEnergyBurned' in k and cal is None and u=='kcal': cal=v
            cal=max(0,min(65534,round(cal))) if cal is not None else None
            gps={}; paths=[]
            for x in e.iter():
                if tag(x)=='FileReference': paths.extend(p for p in routes if p.name==Path(x.get('path','')).name)
            if not paths:
                candidates=[p for p,r in routes.items() if p not in used and r and min(r)>=s-30 and max(r)<=t+30]
                if len(candidates)==1: paths=candidates
            for p in paths: gps.update({round(k):v for k,v in routes[p].items() if s<=k<=t}); used.add(p)
            samples={}
            for k,metric in MET.items():
                rr=list(db.execute('select start,value,unit,source from records where type=? and start between ? and ? order by start',(k,s,t)))
                preferred=[r for r in rr if r[3]==a.get('sourceName')]; rr=preferred or rr
                for stamp,v,u,source in rr:
                    v=num(v)
                    if v is None or v<0 or (metric=='hr' and not 0<v<255) or (metric=='cad' and v>=255) or (metric=='power' and v>=65535): continue
                    samples.setdefault(round(stamp),{})[metric]=round(v)
            pts=[]; cumulative=0; prev=None
            for stamp in sorted(set(gps)|set(samples)):
                g=gps.get(stamp); m=samples.get(stamp,{})
                if g:
                    if prev: cumulative+=hav(prev,g)
                    prev=g
                pts.append((stamp,(g,m.get('hr'),cumulative if g else None,m.get('cad'),m.get('power'))))
            if dist is None and gps: dist=cumulative
            if len(pts)>99998: raise ValueError('too many points; requires splitting')
            sport,sub=SPORT.get(typ,(0,0)); name=f'{datetime.fromtimestamp(s,timezone.utc):%Y%m%d_%H%M%S}_{i:06d}_{typ}'
            write_fit(out/'fit'/f'{name}.fit',s,t,dur,dist,cal,sport,sub,pts); write_tcx(out/'tcx'/f'{name}.tcx',s,t,dur,dist,cal,sport,pts); seen.add(key); row.update(status='converted',file=name,gps_points=len(gps),heart_rate_points=sum(v[1] is not None for _,v in pts),distance_m=dist,source=a.get('sourceName'))
        except Exception as ex: row['error']=str(ex)
    # Unmatched routes: preserve as original, and export timed GPS-only activity without inventing sport.
    for p,r in routes.items():
        if p in used or not r: continue
        try:
            pts=[]; prev=None; d=0
            for t,g in sorted(r.items()):
                if prev: d+=hav(prev,g)
                prev=g; pts.append((t,(g,None,d,None,None)))
            s,t=pts[0][0],pts[-1][0]
            if t<=s or len(pts)>99998: raise ValueError('invalid route length')
            name='route_'+hashlib.sha256(str(p.relative_to(xml.parent)).encode()).hexdigest()[:16]; write_fit(out/'fit'/f'{name}.fit',s,t,t-s,d,None,0,0,pts); write_tcx(out/'tcx'/f'{name}.tcx',s,t,t-s,d,None,0,pts); report.append({'status':'route_only','file':name,'source':p.name})
        except Exception as ex: issues.append(f'{p.name}: {ex}')
    counts=dict(db.execute('select type,count(*) from records group by type')); db.close(); (out/'report.json').write_text(json.dumps({'activities':report,'record_counts':counts,'issues':issues},ensure_ascii=False,indent=2),encoding='utf-8'); print('Output:',out,'; activities:',len(report))
    from fitbit import export
    export(out/'archive'/'health.sqlite',out/'fitbit_import')
    from wellness import export as wellness_export
    wellness_export(out/'archive'/'health.sqlite',out/'wellness')
    from health_csv import export as csv_export
    csv_export(out/'archive'/'health.sqlite',out/'health_csv')
def main():
    p=argparse.ArgumentParser(); p.add_argument('input',nargs='?'); p.add_argument('output',nargs='?'); a=p.parse_args()
    if not a.input:
        from tkinter import Tk,filedialog
        root=Tk(); root.withdraw(); a.input=filedialog.askopenfilename(title='Select Apple Health ZIP (Cancel to select folder)',filetypes=[('ZIP','*.zip')]); a.input=a.input or filedialog.askdirectory(title='Select Apple Health export folder'); root.destroy()
        if not a.input: return
    src=Path(a.input).resolve(); out=Path(a.output).resolve() if a.output else src.parent/(src.stem+'_garmin_'+datetime.now().strftime('%Y%m%d_%H%M%S'))
    if src.is_dir() and (out==src or src in out.parents): raise ValueError('Output must be outside input folder')
    if src.is_file():
        with tempfile.TemporaryDirectory() as tmp:
            with zipfile.ZipFile(src) as z:
                for n in z.namelist():
                    if not Path(tmp,n).resolve().is_relative_to(Path(tmp).resolve()): raise ValueError('Unsafe ZIP path')
                z.extractall(tmp)
            run(Path(tmp),out)
    else: run(src,out)
if __name__=='__main__': main()
