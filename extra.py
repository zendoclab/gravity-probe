# Additional vacuum checks with a more distant source and detector and refined delays.
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess,os,time
os.chdir(Path(__file__).resolve().parent)
exe=Path('far.exe' if os.name=='nt' else 'far').resolve()
code=Path('cylinder.cpp').read_text().replace('const int rs[]={24,32,40};','const int rs[]={48,64,80};')
Path('far.cpp').write_text(code)
subprocess.run(['g++','-std=c++17','-O3','-march=native','-fno-math-errno','far.cpp','-o',str(exe)],check=True)
near=Path('cylinder.exe' if os.name=='nt' else 'cylinder').resolve()
tasks=[(near,96,.5,.0005,d,64,12) for d in [1.5,.25]]
tasks+=[(near,48,0,.0005,d,64,12) for d in [1.5,.25]]
tasks+=[(exe,32,.5,.0005,d,124,24) for d in [1.5,1.,.25,-1.,0.]]
tasks+=[(exe,32,0,.0005,1.,124,24),(exe,32,.5,0,0,124,24)]
tasks+=[(near,48,.5,.0005,d,64,12) for d in [1.35,1.4,1.45,1.55,1.6,1.65,1.7,.15,.2,.3,.35]]
def test(a):
    e,L,main,seed,d,T,o=a
    r=subprocess.run([str(e),str(L),str(main),str(seed),str(d),str(T),'1',str(o)],check=True,text=True,capture_output=True)
    return [x[4:] for x in r.stdout.splitlines() if x.startswith("row,")]
t=time.perf_counter()
with open("additional.csv","w") as f, ThreadPoolExecutor(max_workers=4) as pool:
    print(Path('vacuum.csv').read_text().splitlines()[0],file=f,flush=True)
    for rows in pool.map(test,tasks):
        assert len(rows)==3
        for row in rows:print(row,file=f,flush=True)
print(len(tasks),time.perf_counter()-t)
