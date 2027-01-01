from pathlib import Path
import csv,json,numpy as np,os
os.chdir(Path(__file__).resolve().parent)
def get(f):
    with open(f) as file:return list(csv.DictReader(file))
def tr(data):
    return ''.join('<tr>'+''.join(f'<td>{s}</td>' for s in a)+'</tr>' for a in data)
v=get("vacuum_summary.csv")
def scan(R):
    data=[tuple(float(r[k]) for k in ['delay','gain','delta_plus','delta_out','delta_left']) for r in v if all(float(r[k])==x for k,x in [('L',48),('origin',12),('seed',.0005),('sign',1),('R',R),('end',64),('background',.5)])]
    return sorted(data)
series=[scan(r) for r in [24,32,40]]
assert all(len(a)==44 for a in series)
sel=next(i for i,r in enumerate(series[2]) if r[0]==1.5)
def D(v):return f'{v:,.3f}'
def chart(xs,ys,lo,hi,ymax,xticks,yticks,clr,idname,axis,mark=False,ref=None):
    X=lambda x:56+600*(x-lo)/(hi-lo)
    Y=lambda y:209-183*y/ymax
    s=f'<svg viewBox="0 0 688 252" role="img" aria-label="{axis}">'
    for y in yticks:
        s+=f'<path d="M56 {Y(y)}h600" stroke="#d4e0e1"/><text x="46" y="{Y(y)+5}" text-anchor="end">{y:g}</text>'
    for x in xticks:
        s+=f'<text text-anchor="middle" x="{X(x)}" y="237">{x:g}</text>'
    if ref is not None:s+=f'<path d="M56 {Y(ref)}h600" stroke-dasharray="5 4" stroke-width="1.6" stroke="#5b6468"/>'
    pts=' '.join(f'{X(x):.2f},{Y(y):.2f}' for x,y in zip(xs,ys))
    s+=f'<polyline id="{idname}" points="{pts}" fill="none" stroke="{clr}" stroke-width="3.3" stroke-linejoin="round"/>'
    if mark:
        s+='<g id="dots">'+''.join(f'<circle cx="{X(x)}" cy="{Y(y)}" r="2.6" fill="{clr}"/>' for x,y in zip(xs,ys))+'</g>'
        s+=f'<circle id="point" cx="{X(xs[sel])}" cy="{Y(ys[sel])}" r="7.5" fill="#d25231" stroke="#fff" stroke-width="2"/>'
    return s+'</svg>'
chart1=chart([x[0] for x in series[2]],[x[1] for x in series[2]],-4,4,5,range(-4,5),range(6),'#00726c','gainline','탐사파의 위치 차이에 따른 편광별 유출 배율',True,1)
wave=np.genfromtxt('match_2400_0.27_0.001.csv',delimiter=',',names=True)
w=wave[(wave['ub']>=5.45)&(wave['ub']<=5.65)]
def pair():
    X=lambda x:58+582*(x-5.45)/.20
    s='<svg viewBox="0 0 688 334" role="img" aria-label="같은 광원뿔로 연결한 중심 곡률과 탐사장 원거리 출력">'
    for i,(y,name,color,unit) in enumerate([(w['R'],'중심 곡률 |R|','#193e62',14000),(w['news_probe']**2,'멀리서 받은 탐사장 출력','#b64324',.014)]):
        top=32+146*i
        Y=lambda val:top+96-96*val/unit
        s+=f'<text x="58" y="{top-10}" style="fill:{color};font-weight:bold">{name}</text>'
        for xx in (5.45,5.5,5.55,5.6,5.65):
            s+=f'<path d="M{X(xx)} {top}v96" stroke="#d7e1e1"/>'
        for val,lab in [(0,"0"),(unit,"14k" if i==0 else "0.014")]:
            s+=f'<text text-anchor="end" x="49" y="{Y(val)+5}">{lab}</text><path d="M58 {Y(val)}h582" stroke="#d7e1e1"/>'
        pts=' '.join(f'{X(t):.2f},{Y(q):.2f}' for t,q in zip(w['ub'],y))
        j=np.argmax(y);xx=X(w['ub'][j]);yy=Y(y[j])
        s+=f'<polyline points="{pts}" stroke="{color}" fill="none" stroke-width="2.5"/><circle cx="{xx}" cy="{yy}" r="4" fill="{color}"/><text x="{xx+8}" y="{yy-3}" style="fill:{color}">{w["ub"][j]:.4f}</text>'
    for t in (5.45,5.5,5.55,5.6,5.65):s+=f'<text text-anchor="middle" x="{X(t)}" y="298">{t}</text>'
    return s+'<text x="350" y="325" text-anchor="middle">본디 시간 u_B</text></svg>'
style="""*{box-sizing:border-box}body{margin:0;color:#142e3e;background:#f5f6f3;font:17px/1.78 "Malgun Gothic","Apple SD Gothic Neo",sans-serif;word-break:keep-all;letter-spacing:-.022em}main,section,header,footer{display:block}main{max-width:850px;padding:42px 45px 55px;background:white;margin:0 auto}header{border-top:4px solid #133348;padding:14px 0 20px}small,.small,figcaption,footer{font-size:14px;color:#496371}header b{float:right}h1{font-size:37px;line-height:1.33;letter-spacing:-.055em;margin:34px 0 18px}h2{font-size:25px;line-height:1.4;letter-spacing:-.04em;margin:10px 0 16px}h3{font-size:18px;margin:26px 0 6px}section{border-top:1px solid #b0c5c8;padding:26px 0 24px}p{margin:8px 0 16px}em{font-style:normal;font-weight:bold;color:#006d65}strong{color:#122f48}.index{color:#006c65;font-size:14px;font-weight:bold;letter-spacing:.02em}.lead{font-size:20px;line-height:1.6}.note{padding:17px 22px;border-left:4px solid #10756e;background:#eff6f5;margin:20px 0 2px}.stats{display:table;table-layout:fixed;width:100%;border-top:1px solid #d4e0e1;padding-top:14px;margin-top:19px}.stats div{display:table-cell;vertical-align:top;padding-right:8px;line-height:1.45}.stats span{font-size:14px;color:#3c5866}.stats b{display:block;font-size:30px;color:#006962;font-variant-numeric:tabular-nums;letter-spacing:-.035em}.stats .minus{color:#b24424}figure{display:block;margin:18px 0 22px;break-inside:avoid}svg{width:100%;display:block;height:auto}svg text{font-size:15px;fill:#4b5e6b;font-family:"Malgun Gothic",sans-serif}table{font-size:15px;line-height:1.6;font-variant-numeric:tabular-nums;width:100%;border-collapse:collapse;text-align:right;margin:15px 0;break-inside:avoid}td,th{padding:9px 8px;border-bottom:1px solid #dbe4e5}td:first-child,th:first-child{text-align:left}th{background:#edf3f4;color:#2f4856}tr:last-child td{font-weight:bold}label,button,select{font:inherit;font-size:15px}button,select{color:#17475a;border:1px solid #99b3b8;background:#fff;padding:5px 9px;border-radius:4px;cursor:pointer}button:hover{background:#e6eeed}.knobs{display:flex;align-items:center;gap:10px;flex-wrap:wrap}input{width:100%;accent-color:#00706a;cursor:pointer;margin:11px 0}footer{border-top:2px solid #1c3b4e;padding-top:14px}a{color:#006860;text-underline-offset:3px}footer p{margin:6px 0}sub,sup{line-height:0}details{margin:16px 0}summary{cursor:pointer;font-weight:bold;color:#00635e}#del{font-weight:bold;color:#006962} @media(max-width:610px){body{font-size:16px}main{padding:22px 16px}h1{font-size:28px}h2{font-size:22px}.lead{font-size:18px}table{font-size:12px}td,th{padding:7px 3px}.stats b{font-size:21px}.stats span{font-size:12px}.note{padding:13px}svg text{font-size:19px}header b{float:none;display:block}.knobs{gap:7px}.small,figcaption{font-size:13px}}@media print{main{padding:0}body{background:white;font-size:11pt}.knobs,input{display:none}h2,h3{break-after:avoid}figure{max-width:620px}section{break-before:auto}.note{break-inside:avoid}}"""
html=f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>중력파와 탐사파의 에너지 수지 | 수치실험 보고서</title><style>{style}</style></head><body><main>
<header><small><b>2027. 01. 01　·　숫자로 본 중력붕괴</b>수치상대론 실험 보고서</small>
<h1>한 점의 곡률이 커질 때,<br>멀리까지 오는 에너지도 커질까?</h1>
<p class="lead">두 모형에서 약한 파동을 더하자 그 파동이 속한 성분에 에너지가 집중됐다. 다른 성분은 그만큼 약해졌다. 중심 곡률이 커질수록 멀리서 측정한 최대 출력이 오히려 작아지는 경우도 있었다.</p>
<div class="note"><strong>노출 특이점에서 에너지를 꺼냈다는 뜻은 아니다.</strong> 원 논문의 일반적인 3차원 진공 초기자료를 재현하지 않았다. 실제 중력파끼리의 상호작용은 원통 대칭으로, 붕괴 임계점 부근의 거동은 구면 대칭 물질파로 나눠 계산했다. 유한하고 매끄러운 구간까지만 비교했다.</div></header>
<section><div class="index">01　진공 중력파 실험</div><h2>탐사파에 1을 더 보내면 어디로 갈까?</h2>
<p>축으로 모이는 강한 + 편광 파동을 준비하고 그 에너지의 0.1%인 × 편광 탐사파를 더했다. 두 편광은 공간이 늘고 줄어드는 방향이 다르다. 파동이 축 부근에서 상호작용한 뒤, 가상의 원통을 통과해 바깥으로 간 에너지를 두 편광별로 적분했다.</p>
<p>같은 위치와 시간 구간에서 배경파만 보낸 결과를 빼고, 처음에 더한 탐사파 에너지를 1로 정했다. 아래는 격자를 가장 촘촘하게 한 대표 사례다.</p>
<table><thead><tr><th>R = 40, d = 1.50</th><th>탐사파 입력 대비</th></tr></thead><tbody>
<tr><td>× 편광으로 추가 유출</td><td>+4.474753</td></tr>
<tr><td>+ 편광의 유출 변화</td><td>−3.475129</td></tr>
<tr><td>두 편광을 합친 유출 변화</td><td>+0.999625</td></tr>
<tr><td>수신면 안에 더 남은 에너지</td><td>+0.000376</td></tr>
<tr><td>유출과 내부 잔량을 합친 변화</td><td>1.0000001</td></tr></tbody></table>
<p class="small">표시값은 각각 반올림했다. 마지막 행은 반올림 전 수치로 계산했다. 배경파와 탐사파의 초기 C-에너지는 각각 0.5와 0.0005다. 긴 원통의 단위 축 길이당 에너지 척도이며, 특정 안테나가 받은 전력과 다르다.</p>
<h3>탐사파를 보내는 시점을 바꿔 보면</h3>
<p>가우스 펄스의 초기 반경 차이 d를 폭 단위로 표시했다. d가 양수이면 탐사파가 더 바깥에서 출발해 늦게 도착한다. 같은 세기로 보내도 타이밍에 따라 증폭과 감쇠가 모두 나타났다.</p>
<figure><div class="index">× 편광 유출량 ÷ 탐사파 입력</div>{chart1}
<figcaption>가로축은 d, 점은 실제 계산한 44개 조건, 선은 점을 이은 것이다. 점선 1은 × 편광 유출과 탐사파 입력이 같은 경우다. 그래프는 폭당 48칸, 위 표는 96칸 해상도다.</figcaption>
<div class="knobs" style="margin-top:16px"><label for="pos">반경 차이 d　<output id="del">+1.50</output></label><label>수신 반경 <select id="radius"><option>24</option><option>32</option><option selected>40</option></select></label><button id="weak">감쇠 예시</button><button id="reset">대표 사례</button></div>
<input aria-label="반경 차이 조건 선택" id="pos" type="range" min="0" max="43" step="1" value="{sel}">
<div class="stats" aria-live="polite"><div><span>× 편광 유출</span><b id="gain">4.475</b></div><div><span>+ 편광 변화</span><b id="lost" class="minus">−3.475</b></div><div><span>전체 유출 변화</span><b id="total">0.99963</b></div></div>
</figure>
<p>수신 반경 40에서 탐색한 값은 d=0.25일 때 <strong>0.219배</strong>, d=1.55일 때 <strong>4.490배</strong>였다. 탐색 범위 안에서의 최솟값과 최댓값이다. 출발 반경과 수신 반경을 모두 두 배로 바꾼 대조 실험에서도 d=1.50의 유출은 4.331배였다.</p>
<h3>같은 편광이면 같은 파형일까?</h3>
<p>탐사파만 보낸 대조군에 비해 d=1.50에서 바깥 방향 × 파동 에너지는 4.476배였다. 두 파형을 시간 방향으로 옮겨 가장 잘 맞는 곳에서 내적을 구했다. 일치하는 파형으로 설명되는 에너지 비중은 <em>65.1%</em>였다. 그 성분만 놓으면 대조군의 2.91배다. 나머지는 파형이 달라졌고, 이 비율도 전기 변환 효율을 뜻하지 않는다.</p>
</section>
<section><div class="index">02　구면 대칭 붕괴 실험</div><h2>중심 곡률은 11.32배, 누적 복사 에너지는 0.33% 증가</h2>
<p>이번에는 중력에 의해 스스로 모이는 무질량 스칼라장의 세기 p를 조금씩 바꿨다. 구면 대칭에서는 독립적인 중력파가 없다. 관측 대상은 중심의 리치 스칼라 절댓값과 멀리 나가는 물질파다. 에너지를 읽는 위치는 수치 좌표에 포함한 미래 빛꼴 무한대다.</p>
<table><thead><tr><th>탐사장 없는 경우</th><th>p = 0.2695</th><th>p = 0.2700</th></tr></thead><tbody>
<tr><td>초기 본디 질량</td><td>0.135925</td><td>0.136371</td></tr>
<tr><td>중심 최대 |R|</td><td>1,138.99</td><td>12,892.92</td></tr>
<tr><td>원거리 최대 출력</td><td>0.29814</td><td>0.16490</td></tr>
<tr><td>같은 시각까지 누적 복사</td><td>0.135912</td><td>0.136359</td></tr>
</tbody></table>
<p>초기 에너지가 0.328% 더 큰 경우에, 같은 본디 시간 6.7까지 나간 에너지가 0.329% 더 컸다. 원거리 최대 출력은 오히려 44.7% 작아졌다. 전체 에너지가 비슷해도 얼마나 좁은 영역에 집중되는지에 따라 중심 곡률이 크게 달라졌다. 두 사례의 비교이며 보편적인 반비례 법칙은 아니다.</p>
<p class="small">p=0.2700에서는 파동이 분산됐다. p=0.2701에서는 2m/r이 0.95를 넘어 계산을 중단했다. 이 중단 기준으로 사건의 지평선이나 특이점 형성을 판정하지 않았다.</p></section>
<section><div class="index">03　붕괴 중에 약한 장을 넣은 실험</div><h2>탐사장이 더 많은 에너지를 싣고 나올 수 있을까?</h2>
<p>서로 구별되는 무질량 스칼라장 두 개를 넣었다. 둘은 공통의 시공간을 통해서만 영향을 주고받는다. 탐사장이 시공간과 원래 붕괴에 주는 영향도 매 단계 다시 계산했다. p=0.27에서 초기 탐사장 반경을 바꾼 뒤, 효과가 컸던 반경 a=1.9를 더 촘촘하게 재계산했다.</p>
<p><strong>서로 다른 두 배율을 구분해야 한다.</strong> 강한 파동과 함께 보낸 탐사장이 싣고 간 에너지는 탐사장만 따로 보냈을 때의 약 7.99배다. 배경에 탐사장을 더하면서 증가한 초기 본디 질량을 1로 놓으면 9.325배다. 중력 결합이 있으므로 두 기준량은 서로 다르다.</p>
<table><thead><tr><th>같은 본디 시간 7.5에서 비교</th><th>에너지 변화</th><th>추가량 기준</th></tr></thead><tbody>
<tr><td>초기 질량 증가</td><td>+0.000021570</td><td>1.000</td></tr>
<tr><td>탐사장 유출</td><td>+0.000201137</td><td>9.325</td></tr>
<tr><td>배경장 유출 변화</td><td>−0.000179567</td><td>−8.325</td></tr>
<tr><td>총유출 변화</td><td>+0.000021570</td><td>1.00003</td></tr></tbody></table>
<p class="small">2,400칸 계산. 남은 질량 변화 −0.0000691과 수치 잔차 −0.0000371은 추가량을 1로 놓은 값이다. 4,800칸에서는 잔차의 절댓값이 0.00000182로 줄었다. 탐사장을 타고 간 에너지는 두 장을 합친 전체 초기 질량의 약 0.147%였다.</p>
<figure>{pair()}<figcaption>위는 중심 곡률, 아래는 무한원에서 읽은 탐사장 출력이다. 같은 광원뿔을 본디 시간으로 맞췄다. 두 봉우리의 시각 차이는 단순 전파 시간이 아니다. 시공간을 통과해 나온 복사를 모두 더한 값이어서 중심 한 점에서 새로 방출된 몫을 고립시킬 수 없다.</figcaption></figure>
<h3>같은 탐사장, 다른 배경</h3>
<table><thead><tr><th>배경 세기 p</th><th>0.2500</th><th>0.2695</th><th>0.2700</th></tr></thead><tbody><tr><td>추가량 대비 탐사장 유출</td><td>1.709배</td><td>4.765배</td><td>9.325배</td></tr></tbody></table>
<p class="small">같은 관측 종료 시각 6.0, a=1.9, 탐사장 진폭 0.001, 2,400칸 기준이다. 탐사장이 배경과 만나는 시간도 달라진다. 곡률의 크기 하나만으로 증폭률을 예측할 수 없다.</p>
</section>
<section><div class="index">04　검산과 해석</div><h2>격자를 바꿔도 같은 효과가 남았는가?</h2>
<table><thead><tr><th>검산 항목</th><th>거친 격자</th><th>중간 격자</th><th>촘촘한 격자</th></tr></thead><tbody>
<tr><td>원통 폭당 칸 수</td><td>24</td><td>48</td><td>96</td></tr><tr><td>× 유출 배율, d=1.50</td><td>4.474767</td><td>4.474754</td><td>4.474753</td></tr>
<tr><td>구면 반경 격자 수</td><td>1,200</td><td>2,400</td><td>4,800</td></tr>
<tr><td>탐사장 유출 배율, a=1.9</td><td>9.321254</td><td>9.324967</td><td>9.325050</td></tr>
<tr><td>에너지 잔차 절댓값 / 추가량</td><td>0.0828%</td><td>0.00371%</td><td>0.000182%</td></tr></tbody></table>
<p>2,400칸에서 반경 좌표의 집중 척도를 0.5에서 0.8로 바꾸면 배율은 9.324616이었다. 약한 장의 진폭을 절반으로 낮추면 9.35959였다. 격자 검산은 수치 오차를 가늠하는 방법이다. 방정식 구현 전체에 대한 외부 검증은 아직 없다.</p>
<div class="note"><strong>엔진에 관한 결론</strong><br>미리 존재하는 강한 파동의 에너지를 원하는 성분으로 옮길 가능성은 수치로 확인했다. 두 파동을 모두 직접 만들고 같은 상태로 복구해야 한다면 초기 투입량을 넘는 에너지가 남지 않았다. 에너지를 실제로 흡수하는 장치, 전기 변환, 반복 운전은 모형에 없다. 특이점이 필요하다는 증거도 없었다.</div>
<h3>어디까지 계산했나</h3>
<p>두 실험은 모두 공간 대칭을 써서 하나의 반경과 시간을 따라 풀었다. 따라서 일반적인 3차원 붕괴에서 특정 방향으로 빠져나오는 복사, 사건의 지평선 바깥에서 형성되는 노출 특이점, 무한대로 향하는 극한이나 양자중력 효과는 판정할 수 없다. 계산에서 구한 값은 유한한 최대치다.</p>
<p>처음 질문에 더 가까이 가려면 대칭을 풀고 주어진 3차원 초기자료에서 강한 파동만 있는 대조군과 약한 탐사파를 더한 실험군을 비교해야 한다. 그때 방향별 복사량과 전체 복사량, 남은 질량을 같은 시간 기준으로 재야 한다.</p>
<details><summary>실행 환경과 수치 방법</summary><p>Intel Core Ultra 7 255H, 메모리 약 32GB, Windows x64. C++17 배정밀도, g++ 15.2, Python 3.11과 NumPy 2.2.6. 원통은 4차 공간 중앙차분과 4차 룽게–쿠타법, 구면은 빛을 따라 나가는 시간 좌표와 반경을 유한 구간으로 옮기는 좌표를 사용했다. 주어진 초기자료로부터 직접 적분했으며 외부 논문에서 가져온 증폭률을 대입하지 않았다.</p><p>원통은 γ를 C-에너지로 정의하고 순유속 −∂γ/∂t를 적분했다. 구면은 무한원에서 장별 뉴스 함수의 제곱을 합산한 뒤 본디 시간에 대해 적분했다. 초기·최종 질량 차이와 별도로 검산했다. 수치는 G=c=1과 각 초기자료의 길이 척도를 채택한 값이다. 모형 사이에서 에너지 수치를 직접 비교할 수 없다.</p></details>
</section>
<footer><strong>계산에 사용한 식과 비교한 연구</strong>
<p><a href="https://arxiv.org/abs/2405.04231">원통 중력파 편광과 C-에너지</a> · 식 13–15, 25–27에서 전자기장을 0으로 설정</p>
<p><a href="https://arxiv.org/abs/gr-qc/9412008">Garfinkle의 구면 붕괴 방정식</a> · <a href="https://arxiv.org/abs/gr-qc/0411078">본디 질량과 원거리 복사</a> · <a href="https://arxiv.org/abs/gr-qc/9802061">임계점 부근의 곡률</a></p>
<p><a href="https://github.com/openai/math/blob/main/lean/docs/390.md">질문의 출발점인 진공 중력붕괴 연구의 범위</a></p>
<p>본문 수치는 이번 로컬 계산 결과다. 원자료, 방정식, 재현 명령은 동봉한 코드 묶음에 담았다.</p></footer>
</main>"""
js="""const S=DATA,el=id=>document.getElementById(id);
function show(){
 const rows=S[el('radius').selectedIndex],i=+el('pos').value;
 const [d,g,b,t,left]=rows[i],X=x=>56+600*(x+4)/8,Y=y=>209-183*y/5;
 el('gainline').setAttribute('points',rows.map(v=>X(v[0])+','+Y(v[1])).join(' '));
 Array.from(el('dots').children).forEach((c,j)=>c.setAttribute('cy',Y(rows[j][1])));
 el('point').setAttribute('cx',X(d));el('point').setAttribute('cy',Y(g));
 el('del').textContent=(d>0?'+':'')+d.toFixed(2);el('gain').textContent=g.toFixed(3);
 el('lost').textContent=(b>0?'+':'')+b.toFixed(3);el('total').textContent=t.toFixed(5);
}
function go(d){el('radius').selectedIndex=2;el('pos').value=S[2].findIndex(r=>r[0]===d);show()}
el('pos').addEventListener('input',show);el('radius').addEventListener('change',show);
el('weak').addEventListener('click',()=>go(.25));el('reset').addEventListener('click',()=>go(1.5));show();""".replace('DATA',json.dumps(series))

path=Path('GravityProbe.html')
path.write_text(html+'<script>'+js+'</script></body></html>',encoding='utf8')
