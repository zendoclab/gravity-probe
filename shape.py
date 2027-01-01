"""Signed outgoing cross-polarization waveform compared with probe-only reference."""
import csv,os,time,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
os.chdir(Path(__file__).resolve().parent)
exe=Path('waveform.exe' if os.name=='nt' else 'waveform').resolve()
code=Path('cylinder.cpp').read_text()
a=code.index('if(argc>8 && n%')
b=code.index('\n',a)
code=code[:a]+r'if(i==2)printf("wave,%.14g,%.16g,%.16g\n",t,sqrt(rs[i]/8.)*exp(-q)*(v-dx(a,j,&U::f)),sqrt(rs[i]/8.)*exp(-q)*(v+dx(a,j,&U::f)));'+code[b:]
Path('waveform.cpp').write_text(code)
subprocess.run(['g++','-O3','-march=native','-fno-math-errno','-std=c++17','waveform.cpp','-o',str(exe)],check=True)
def test(tup):
    L,a,d=tup
    r=subprocess.run([str(exe),str(L),str(a),'0.0005',str(d)],text=True,capture_output=True,check=True)
    data=[s[5:] for s in r.stdout.splitlines() if s.startswith("wave,")]
    Path(f'wave_{L}_{a}_{d}.csv').write_text("t,Bcross,Across\n"+'\n'.join(data)+'\n')
tasks=[(L,a,d) for L in (24,48) for d in (1,1.5,.25) for a in (0,.5)]
with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(test,tasks))
print(len(tasks),'waveforms')
