"""Export every recorded HealthKit type without changing values or units."""
import argparse, csv, hashlib, re, sqlite3, json
from pathlib import Path
from convert import iso

def export(database, output):
    out = Path(output); out.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(Path(database).resolve().as_uri()+'?mode=ro', uri=True) as db:
        manifest = {}
        for kind, count in db.execute('select type,count(*) from records group by type'):
            name = re.sub(r'[^a-zA-Z0-9_-]', '_', kind or 'unknown')[:100]+'_'+hashlib.sha256(str(kind).encode()).hexdigest()[:10]+'.csv'
            with (out/name).open('w', encoding='utf-8-sig', newline='') as f:
                w=csv.writer(f); w.writerow(['start_utc','end_utc','source','value','unit','original_xml'])
                for s,e,source,value,unit,xml in db.execute('select start,end,source,value,unit,xml from records where type is ? order by start',(kind,)):
                    w.writerow([iso(s),iso(e),source,value,unit,xml])
            manifest[name]={'type':kind,'records':count}
        (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Health CSV types:',len(manifest))

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('database'); p.add_argument('output'); a=p.parse_args(); export(a.database,a.output)
