"""Diagnostics and energy ledgers. Run after all four batch scripts finish."""
from pathlib import Path
import os,csv,math
import numpy as np
os.chdir(Path(__file__).resolve().parent)
def get(file):
    with open(file) as f:return [{k:float(v) for k,v in row.items()} for row in csv.DictReader(f)]
def put(file,rows):
    with open(file,"w",newline='') as f:
        wr=csv.DictWriter(f,fieldnames=rows[0].keys());wr.writeheader();wr.writerows(rows)
def scalar():
    out=[]
    for x in get('sphere.csv'):
        if x['N']!=2400 or x['stop']:continue
        v=np.genfromtxt('spherical_'+str(x['p'])+'.csv',delimiter=',',names=True)
        j=np.argmax(v['abs_R']);t=v['ub'][j];u=v['u'][j]
        interp=lambda time: np.interp(time,v['ub'],v['E'])
        w=1/np.sqrt(x['Rmax'])
        z=np.interp([u-w/2,u+w/2],v['u'],v['E'])
        x.update(ub_Rpeak=t,L_at_Rpeak=v['L'][j],energy_at_Rpeak=v['E'][j],peak_window_E=z[1]-z[0],common_E=interp(6.7) if v['ub'][-1]>=6.7 else '',Erel=x['Erad']/x['M0'])
        print('S',x['p'],x['Rmax'],x['Lmax'],t,x['L_at_Rpeak'],x['peak_window_E'],x['common_E'],x['Erel'])
        out.append(x)
    put('scalar_summary.csv',out)
def waveform():
    out=[]
    for L in (24,48):
        for d in (1,1.5,.25):
            w=[np.genfromtxt(f'wave_{L}_{a}_{d}.csv',delimiter=',',names=True) for a in (0,.5)]
            x,y=[s['Bcross'] for s in w]
            dt=1/(2*L)
            xx=np.dot(x,x);yy=np.dot(y,y)
            maxlag=4*2*L
            corr=np.convolve(y,x[::-1])[len(y)-1-maxlag:len(y)+maxlag]/np.sqrt(xx*yy)
            j=np.argmax(np.abs(corr))
            G=yy/xx
            item=dict(L=L,d=d,outgoing_ratio=G,outgoing=y.dot(y)*dt,ingoing=w[1]['Across'].dot(w[1]['Across'])*dt,overlap0=corr[maxlag],best_overlap=corr[j],lag=(j-maxlag)*dt,shape_fraction=corr[j]**2,same_shape_gain=G*corr[j]**2)
            print('wave',item)
            out.append(item)
    put('shape_metrics.csv',out)
def vacuum():
    a=get('vacuum.csv')+get('additional.csv')
    out=[]
    for x in a:
        z=lambda k:x[k]
        E=z('inside0plus')+z('inside0cross')
        F=z('Fplus')+z('Fcross'); left=z('leftplus')+z('leftcross')
        x['relerr']=(F+left-E)/E
        x['through']=F/E
        x['gain']=z('Fcross')/z('inside0cross') if z('seed') else ''
        x['delta_plus']=x['delta_out']=x['delta_left']=x['balance']=''
        ref=[y for y in a if y['seed']==0 and all(y[v]==z(v) for v in ('L','sign','background','R','end','origin'))]
        if ref and z('seed'):
            b=ref[0]
            x['delta_plus']=(z('Fplus')-b['Fplus'])/z('inside0cross')
            x['delta_out']=x['gain']+x['delta_plus']
            x['delta_left']=(left-b['leftplus']-b['leftcross'])/z('inside0cross')
            x['balance']=x['delta_out']+x['delta_left']-1
        out.append(x)
    put('vacuum_summary.csv',out)
    print(len(a)//3,'runs, worst budget error',max(abs(x['relerr']) for x in a))
    for x in a:
        if x['seed'] and (x['L']==96 and x['R']==40 or x['R']==80 or x['end']==92 and x['R']==40):
            print('V',*[x[k] for k in ['L','delay','R','background','gain','delta_plus','delta_out','delta_left','balance','relerr']])
if __name__=='__main__':
    scalar(); waveform(); vacuum()
