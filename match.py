# Final check at the most promising sampled scalar radius, using a common Bondi time.
from pathlib import Path
import os,time,subprocess,csv
from concurrent.futures import ThreadPoolExecutor
import numpy as np
os.chdir(Path(__file__).resolve().parent)
exe=Path('matched.exe' if os.name=='nt' else 'matched').resolve()
s=Path('dual.cpp').read_text().replace(r'%.12g\n",u,B,t.M,t.R,t.z,sq(t.news),E,t.C);',r'%.12g,%.15g,%.15g,%.15g,%.15g\n",u,B,t.M,t.R,t.z,sq(t.news),E,t.C,probe,t.news.b,E,t.M);')
assert 'probe,t.news.b' in s
Path('matched.cpp').write_text(s)
subprocess.run(['g++','-O3','-march=native','-fno-math-errno','-std=c++17','matched.cpp','-o',str(exe)],check=True)
tasks=[(1200,.27,.001),(1200,.27,0),(1200,0,.001),(2400,.27,.001),(2400,.27,0),(2400,0,.001),(2400,.27,.0005),(2400,.2695,.001),(2400,.2695,0),(2400,.25,.001),(2400,.25,0)]
def sim(args):
    n,p,e=args
    r=subprocess.run([str(exe),str(n),str(p),'0.5','5',str(e),'1.9','trace'],check=True,text=True,capture_output=True)
    name=f'match_{n}_{p}_{e}.csv'
    tab=[x[5:].split(',') for x in r.stdout.splitlines() if x.startswith('time,')]
    vals=np.array(tab,dtype=float)[:,[0,1,11,3,4,5,10,7,8,9]]
    np.savetxt(name,vals,delimiter=',',fmt='%.14g',header='u,ub,M,R,z,L,E,C,Eprobe,news_probe',comments='')
    assert r.stdout.splitlines()[-1].split(',')[4]=='0'
    print(args,vals.shape,flush=True)
    return vals
t0=time.perf_counter()
with ThreadPoolExecutor(max_workers=4) as pool:
    runs=dict(zip(tasks,pool.map(sim,tasks)))
rows=[]
# choose ub=6.0 (all collapsing backgrounds have advanced beyond it) and common 7.5 for p=.27.
for (n,p,e),a in runs.items():
    if not e or not p:continue
    b=runs[n,p,0]
    for ub in (6.,6.7,7.5):
        if ub>min(a[-1,1],b[-1,1]):continue
        def at(x,k):return np.interp(ub,x[:,1],x[:,k])
        dm=a[0,2]-b[0,2];ep=at(a,8);diff=at(a,6)-at(b,6);rem=at(a,2)-at(b,2)
        ref=runs[n,0,.001][-1,8] if e==.001 else ''
        row=dict(N=n,p=p,eps=e,ub=ub,added_mass=dm,probe_out=ep,main_change=diff-ep,total_change=diff,left_change=rem,
          gain=ep/dm,net=(diff+rem)/dm,budget_error=(diff+rem-dm)/dm,isolated_E=ref,
          vs_isolated=(ep/ref if ref else ''),max_R=a[:,3].max(),max_relative_error=max(abs(a[:,2]+a[:,6]-a[0,2]))/a[0,2])
        rows.append(row)
with open('matched_summary.csv','w',newline='') as file:
    writer=csv.DictWriter(file,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
print(len(tasks),'matched runs; seconds',time.perf_counter()-t0)
