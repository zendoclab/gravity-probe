"""Populate the browser explorer with lightweight series from the CSV archive."""
from check import load_s, read, series, matched, one, Path, np
import json
ts=np.linspace(5,5.9,901)
data=dict(cyl={},sphere=[],waves=[],dual=[])
for r in [24,32,40]:
    table=series(r)
    assert len(table)==44
    data['cyl'][r]=table.round(11).tolist()
for p in [.2695,.2699,.27]:
    r=load_s(p)
    data['sphere'].append(dict(p=p,R=max(r['abs_R']),L=max(r['L']),E=np.interp(6.7,r['ub'],r['E']),M=r['M'][0],
        t=float(r['ub'][np.argmax(r['abs_R'])]),ys=[np.interp(ts,r['ub'],r[k]).round(8).tolist() for k in ['abs_R','L']]))
for s in ['0','0.5']:
    r=read(f'wave_48_{s}_1.5')
    data['waves'].append(np.interp(np.linspace(48,59,529),r['t'],r['Bcross']).round(9).tolist())
for p,u,e in [(.25,6,.001),(.2695,6,.001),(.27,6,.001),(.27,7.5,.001),(.27,7.5,.0005)]:
    r=one(read('matched_summary'),N=2400,p=p,eps=e,ub=u)
    data['dual'].append([p,u,e,*matched(p=p,e=e,u=u).tolist(),r['added_mass']])
file=Path('index.html')
s=file.read_text(encoding='utf8')
a='id="series" type="application/json">'
i=s.index(a)+len(a)
s=s[:i]+json.dumps(data,allow_nan=False,separators=(',',':'))+s[s.index('</script>',i):]
file.write_text(s,encoding='utf8')
