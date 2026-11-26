import argparse, csv, math, random, sqlite3, statistics, gzip, zlib, bz2, json
from pathlib import Path
from datetime import datetime, timedelta
from .model import heating, lighting, power, thermal_step

FIELDS = ('indoor_temperature','outdoor_temperature','illuminance','power_w','baseline_w')

def run(days, seed, output):
    output.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    db = sqlite3.connect(output / 'experiment.db')
    db.executescript('''DROP TABLE IF EXISTS clean; DROP TABLE IF EXISTS raw; DROP TABLE IF EXISTS devices;
    CREATE TABLE devices(id INTEGER PRIMARY KEY, name TEXT);
    INSERT INTO devices VALUES(1,'simulated room');
    CREATE TABLE raw(id INTEGER PRIMARY KEY, device_id INTEGER REFERENCES devices(id), timestamp TEXT, motion INTEGER, occupied INTEGER, indoor_temperature REAL, outdoor_temperature REAL, illuminance REAL, power_w REAL, baseline_w REAL);
    CREATE TABLE clean(id INTEGER PRIMARY KEY REFERENCES raw(id), indoor_temperature REAL, outdoor_temperature REAL, illuminance REAL, power_w REAL, baseline_w REAL);''')
    db.execute('PRAGMA foreign_keys=ON')
    t = base = 20.; h = l = bh = False; last_motion = -100
    raw = []; truth = []
    start = datetime(2026,11,1)
    for i in range(days*1440):
        hour = i%1440/60; weekend = (start+timedelta(minutes=i)).weekday()>=5
        present = (7<=hour<9 or 18<=hour<23 or (weekend and 9<=hour<18))
        motion = int(present and rng.random()<.8)
        if motion: last_motion=i
        occupied = i-last_motion<2
        outside=5+4*math.sin(2*math.pi*(hour-8)/24)+rng.gauss(0,.3)
        lux=max(0, 700*math.sin(math.pi*(hour-7)/10)) if 7<=hour<=17 else 0
        h=heating(h,t,occupied); l=lighting(l,lux,occupied); bh=heating(bh,base,True)
        vals=[round(t,3),round(outside,3),round(lux,2),power(h,l),power(bh,7<=hour<9 or 17<=hour<23)]
        truth.append(vals[:]); noisy=vals[:]
        for j in range(4):
            r=rng.random()
            if r<.01: noisy[j]=None
            elif r<.02: noisy[j]=(-999 if j!=2 else 999999)
            elif j<3: noisy[j]=round(noisy[j]+rng.gauss(0,.1 if j<2 else 3),3)
        raw.append((i+1,1,(start+timedelta(minutes=i)).isoformat(),motion,int(occupied),*noisy))
        t=thermal_step(t,outside,h); base=thermal_step(base,outside,bh)
    db.executemany('INSERT INTO raw VALUES(?,?,?,?,?,?,?,?,?,?)',raw)
    bounds=[(-10,50),(-40,50),(0,10000),(0,1520),(0,1520)]
    columns=[]; repaired=0
    for j,(lo,hi) in enumerate(bounds):
        col=[r[5+j] for r in raw]; valid=[k for k,v in enumerate(col) if v is not None and lo<=v<=hi]
        if not valid: raise ValueError('No valid data')
        import bisect
        for k,v in enumerate(col):
            if v is None or not lo<=v<=hi:
                p=bisect.bisect_left(valid,k); a=valid[max(0,p-1)]; b=valid[min(p,len(valid)-1)]
                col[k]=col[a] if a==b else col[a]+(col[b]-col[a])*(k-a)/(b-a); repaired+=1
        columns.append(col)
    clean=[(i+1,*v) for i,v in enumerate(zip(*columns))]
    db.executemany('INSERT INTO clean VALUES(?,?,?,?,?,?)',clean); db.commit()
    rows=db.execute('SELECT timestamp,motion,occupied,c.indoor_temperature,c.outdoor_temperature,c.illuminance,c.power_w,c.baseline_w FROM raw r JOIN clean c USING(id) ORDER BY id').fetchall(); db.close()
    with (output/'clean.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(('timestamp','motion','occupied',*FIELDS)); w.writerows(rows)
    daily=[]
    for d in range(days):
        rr=rows[d*1440:(d+1)*1440]; daily.append([d+1,sum(r[6] for r in rr)/60000,sum(r[7] for r in rr)/60000,sum(r[2] for r in rr)/60])
    e=sum(r[1] for r in daily); b=sum(r[2] for r in daily)
    data=(output/'clean.csv').read_bytes(); sizes={}
    for name,enc,dec in [('gzip',gzip.compress,gzip.decompress),('zlib',zlib.compress,zlib.decompress),('bzip2',bz2.compress,bz2.decompress)]:
        packed=enc(data); assert dec(packed)==data; (output/('clean.csv.'+name)).write_bytes(packed); sizes[name]=len(packed)
    report=dict(records=len(rows),repaired_values=repaired,iot_kwh=e,baseline_kwh=b,saving_percent=100*(b-e)/b,original_bytes=len(data),compressed_bytes=sizes,best=min(sizes,key=sizes.get),seed=seed)
    (output/'report.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2))
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    for name,series,ylabel in [('daily_energy',[(1,'IoT'),(2,'Baseline')],'kWh'),('daily_presence',[(3,'Presence')],'Hours')]:
        fig,ax=plt.subplots()
        for j,label in series: ax.plot([r[0] for r in daily],[r[j] for r in daily],label=label)
        ax.set(xlabel='Day',ylabel=ylabel); ax.legend(); fig.tight_layout(); fig.savefig(output/(name+'.png'),dpi=160); plt.close(fig)
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--days',type=int,default=30); p.add_argument('--seed',type=int,default=42); p.add_argument('--output',type=Path,default=Path('data/experiment')); a=p.parse_args(); assert a.days>0; run(a.days,a.seed,a.output)
