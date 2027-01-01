# Independent changes of resolution and radial mapping for a=1.9
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os,subprocess,csv,numpy as np
os.chdir(Path(__file__).resolve().parent)
exe=Path('matched.exe' if os.name=='nt' else 'matched').resolve()
if not exe.exists(): raise RuntimeError('run match.py first')
def case(t):
    n,s,e=t
    y=subprocess.run([str(exe),str(n),'.27',str(s),'5',str(e),'1.9','trace'],check=True,capture_output=True,text=True)
    assert y.stdout.splitlines()[-1].split(',')[4]=='0'
    x=np.array([l.split(',')[1:] for l in y.stdout.splitlines() if l.startswith('time,')],float)
    assert x[-1,1]>7.5
    vals=[np.interp(7.5,x[:,1],x[:,k]) for k in [11,10,8]]
    return np.array([x[0,11],*vals,x[:,3].max(),x[:,5].max()])
runs=[(n,s,e) for n,s in [(2400,.8),(4800,.5)] for e in (0,.001)]
with ThreadPoolExecutor(max_workers=4) as pool:
    d=dict(zip(runs,pool.map(case,runs)))
with open('refine.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['N','s','ub','M0main','M0both','added_mass','probe_out','delta_out','delta_left','gain','relerr','Rmain','Rboth','Lmain','Lboth'])
    for n,s in [(2400,.8),(4800,.5)]:
        a=d[n,s,0];b=d[n,s,.001];diff=b-a
        row=[n,s,7.5,a[0],b[0],diff[0],b[3],diff[2],diff[1],b[3]/diff[0],(diff[1]+diff[2])/diff[0]-1,a[4],b[4],a[5],b[5]]
        print(row,flush=True);w.writerow(row)
