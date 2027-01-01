from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os,subprocess,time
os.chdir(Path(__file__).resolve().parent)
exe=Path('dual.exe' if os.name=='nt' else 'dual').resolve()
if not exe.exists() or Path('dual.cpp').stat().st_mtime>exe.stat().st_mtime:
    subprocess.run(['g++','-std=c++17','-O3','-march=native','-fno-math-errno','dual.cpp','-o',str(exe)],check=True)
def case(c):
    n,p,e,a=c
    r=subprocess.run([str(exe),str(n),str(p),'0.5','4',str(e),str(a)],capture_output=True,text=True,check=True)
    return r.stdout.splitlines()[-1][4:]
if __name__=='__main__':
    tasks=[(n,.27,.001,a) for n in (600,1200) for a in (.8,.9,1,1.1,1.2,1.3,1.4,1.5,1.6)]
    tasks+=[(n,.2695,.001,1.2) for n in (600,1200,2400)]
    tasks+=[(2400,.27,.001,a) for a in (1.2,1,1.4)]
    tasks+=[(1200,.27,.0005,1.2),(1200,.27,0,1.2),(1200,0,.001,1.2)]
    t0=time.perf_counter()
    with ThreadPoolExecutor(max_workers=5) as pool:
        with open('dual.csv','w') as f:
            print(Path('sphere.csv').read_text().splitlines()[0]+',epsilon,a,Eprobe',file=f)
            for row in pool.map(case,tasks):print(row,file=f,flush=True)
    print(len(tasks),'dual runs; seconds', time.perf_counter()-t0)
