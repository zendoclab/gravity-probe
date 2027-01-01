"""Recompute all ratios quoted in the preprint using the distributed solver outputs."""
from pathlib import Path
import os, numpy as np
os.chdir(Path(__file__).resolve().parent)
def read(name):
    return np.genfromtxt(name+'.csv',delimiter=',',names=True)
def one(rows,**params):
    for key,value in params.items():
        rows=rows[rows[key]==value]
    assert len(rows)==1,params
    return rows[0]
def near(x,y,tol=5e-7):
    assert np.allclose(x,y,rtol=0,atol=tol),(x,y)
v=np.concatenate([read('vacuum'),read('additional')])
def sweep(R=40,L=48,seed=.0005):
    rows=v[(v['origin']==12)&(v['end']==64)&(v['sign']==1)&(v['background']==.5)&(v['seed']==seed)&(v['L']==L)&(v['R']==R)]
    return np.sort(rows,order='delay')
def series(R=40,L=48):
    b=sweep(R,L,0)[0]
    a=sweep(R,L)
    d=a['inside0cross']
    return np.array([a['delay'],a['Fcross']/d,(a['Fplus']-b['Fplus'])/d,
                     (a['leftplus']+a['leftcross']-b['leftplus']-b['leftcross'])/d]).T
def load_s(p):
    return read('spherical_'+str(p))
def matched(n=2400,p=.27,e=.001,u=7.5):
    a,b=[read(f'match_{n}_{p}_{i}') for i in (e,0)]
    def at(r,k):
        assert r['ub'][0]<=u<=r['ub'][-1]
        return np.interp(u,r['ub'],r[k])
    dm=a['M'][0]-b['M'][0]
    out=at(a,'E')-at(b,'E')
    probe=at(a,'Eprobe')
    remain=at(a,'M')-at(b,'M')
    return np.array([probe,out-probe,out,remain,remain+out-dm])/dm
if __name__=='__main__':
    assert len(v)==390 and len(read('sphere'))==39
    rel=(v['Fplus']+v['Fcross']+v['leftplus']+v['leftcross'])/(v['inside0plus']+v['inside0cross'])-1
    assert max(abs(rel))<3.51e-7
    for r in (24,32,40):
        a=series(r)
        assert len(a)==44 and np.isfinite(a).all()
    i,j=np.argmin(a[:,1]),np.argmax(a[:,1])
    near([*a[i,:2],*a[j,:2]],[.25,.218766,1.55,4.490370])
    for l,g in zip([24,48,96],[4.47476723,4.47475427,4.47475344]):
        t=series(40,l)
        _,x,y,z=t[t[:,0]==1.5][0]
        near(x,g)
        print('cylinder',l,x,y,z,x+y+z-1)
    near([x,y,z],[4.47475344,-3.47512889,.000375554])
    aa,bb=[read(f'wave_48_{b}_1.5')['Bcross'] for b in ['0','0.5']]
    rho=np.correlate(bb,aa,'full')[len(aa)-1-384:len(aa)+384]/np.linalg.norm(aa)/np.linalg.norm(bb)
    overlap=np.max(abs(rho))
    near([overlap,overlap**2*(bb@bb)/(aa@aa)],[.80686336,2.91424989])
    a,b=map(load_s,[.2695,.27])
    ratio=np.array([max(b[k])/max(a[k]) for k in ['abs_R','L']]+[np.interp(6.7,b['ub'],b['E'])/np.interp(6.7,a['ub'],a['E'])])
    print('single-field ratios',ratio)
    near(ratio,[11.32,.5531,1.00329],.001)
    near(matched(),[9.324967,-8.324935,1.000032,-.00006909,-.00003706])
    for r in read('matched_summary'):
        gain,main,total,rem,res=matched(int(r['N']),float(r['p']),float(r['eps']),r['ub'])
        near([gain,res],[r['gain'],r['budget_error']],1e-7)
    t=one(read('refine'),N=4800)
    near(t['probe_out']/t['added_mass'],9.32505012)
    near((t['delta_out']+t['delta_left'])/t['added_mass']-1,-1.81966e-6,1e-10)
    print('two-field ratios',matched())
    print('All numerical checks passed.')
