from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os,subprocess,time
os.chdir(Path(__file__).resolve().parent)
exe=Path('scalar.exe' if os.name=='nt' else 'scalar').resolve()
if not exe.exists() or Path('scalar.cpp').stat().st_mtime>exe.stat().st_mtime:
    subprocess.run(['g++','-std=c++17','-O3','-march=native','-fno-math-errno','scalar.cpp','-o',str(exe)],check=True)
def case(c):
    t=time.perf_counter();n,p=c
    r=subprocess.run([str(exe),str(n),str(p),'0.5','4','trace'],capture_output=True,text=True,check=True)
    lines=r.stdout.splitlines()
    if n==2400 and lines[-1].split(',')[4]=='0':
        Path(f'spherical_{p}.csv').write_text('u,ub,M,abs_R,z,L,E,C\n'+'\n'.join(x[5:] for x in lines if x.startswith('time,'))+'\n')
    print(c,round(time.perf_counter()-t,2),flush=True)
    return lines[-1][4:]
if __name__=='__main__':
    tasks=[(n,p) for n in (600,1200,2400) for p in (.2,.25,.26,.265,.268,.269,.2695,.2699,.27,.2701,.2702,.2705,.271)]
    t0=time.perf_counter()
    with ThreadPoolExecutor(max_workers=int(os.environ.get('GW_WORKERS','5'))) as pool:
        with open('sphere.csv','w') as f:
            print('N,p,s,stop,u_end,ub_end,M0,Mend,Erad,Rmax,upeak,Lmax,Cmax,zmax,max_error',file=f)
            for row in pool.map(case,tasks):
                print(row,file=f,flush=True)
    print(len(tasks),'scalar runs; seconds', time.perf_counter()-t0)
