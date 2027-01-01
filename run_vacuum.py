from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess,time,os,sys,csv
os.chdir(Path(__file__).resolve().parent)
exe=Path('cylinder.exe' if os.name=='nt' else 'cylinder').resolve()
if not exe.exists() or Path('cylinder.cpp').stat().st_mtime>exe.stat().st_mtime:
    subprocess.run(['g++','-std=c++17','-O3','-march=native','-fno-math-errno','cylinder.cpp','-o',str(exe)],check=True)
cols='L,background,seed,delay,end,sign,origin,R,E0plus,E0cross,inside0plus,inside0cross,Fplus,Fcross,leftplus,leftcross,Pmax,tmax,K_axis_plus_only,tK,Eendplus,Eendcross'
cases=[]
def add(L,a,s,d,T=64,sign=1,o=12):
    c=(L,a,s,d,T,sign,o)
    if c not in cases:cases.append(c)
for L in [24,48,96]:
    for d in [0,1,-1,2]:
        add(L,.5,.0005,d)
    add(L,.5,0,0);add(L,0,.0005,1)
for L in [24,48]:
    for d in [i*.25 for i in range(-16,17)]:add(L,.5,.0005,d)
for a in [.025,.05,.1,.2,.35,.65,.8,1.]:
    add(48,a,0,0);add(48,a,a*.001,1)
for s in [.00005,.000125,.00025,.002,.005]:
    add(48,.5,s,1)
for sg in [-1]:
    for d in [-2,-1,0,1,2]:add(48,.5,.0005,d,64,sg)
for o in [10,14,16]:
    add(48,.5,.0005,1,64,1,o)
for a,s,d in [(.5,0,0),(.5,.0005,1),(0,.0005,1)]:add(48,a,s,d,92)
def case(c):
    t=time.perf_counter()
    rec=(c[0]==96 and c[3] in [1,0] and not (c[3]==0 and c[2]>0))
    r=subprocess.run([str(exe),*map(str,c)]+(['trace'] if rec else []),capture_output=True,text=True,check=True)
    lines=r.stdout.splitlines()
    if rec:
        name='both' if c[1] and c[2] else 'main' if c[1] else 'probe'
        Path('trace_'+name+'.csv').write_text('t,R,power_plus,power_cross,Fplus,Fcross\n'+'\n'.join(x[6:] for x in lines if x.startswith('trace,'))+'\n')
    rows=[x[4:] for x in lines if x.startswith('row,')]
    assert len(rows)==3
    print(c,round(time.perf_counter()-t,2),flush=True)
    return rows
if __name__=='__main__':
    t0=time.perf_counter()
    with ThreadPoolExecutor(max_workers=int(os.environ.get("GW_WORKERS",'6'))) as pool:
        with open('vacuum.csv','w') as f:
            print(cols,file=f)
            for rows in pool.map(case,cases):
                for row in rows:print(row,file=f)
                f.flush()
    print(len(cases),'vacuum runs; seconds', time.perf_counter()-t0)
