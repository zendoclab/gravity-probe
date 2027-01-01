# 강한 중력장에서 탐사파가 얻는 에너지

2027-01-01 · 실험 기록과 재현 코드

이 자료는 원통 대칭 진공과 구면 대칭 아인슈타인–무질량 스칼라장 방정식을 각각 푼 탐색적 수치실험이다. 3차원 노출 특이점 형성 논문의 초기자료를 재현하지 않았다. 두 모형의 에너지 정의는 다르다. 결과를 줄, 와트, 포집 가능한 전기 에너지로 해석하면 안 된다. 장치에 관한 성능 실험이나 관측 결과도 아니다.

## 실행

- 원 실행 환경은 Windows x64, Core Ultra 7 255H, RAM 약 32 GB, g++ 15.2.0, Python 3.11.9, NumPy 2.2.6이다.
- C++17 g++, Python 3과 NumPy를 사용한다. 원본 CSV를 보존하려면 별도 복사본에서 실행한다. 실행 파일은 포함하지 않는다. 폴더를 연 뒤 아래 명령을 순서대로 실행한다. 대소문자나 스레드 수는 결과 순서에 관여하지 않는다. 컴파일러와 CPU에 따라 부동소수점의 끝자리가 달라질 수 있다.
- 빠른 확인은 첫 번째 코드 블록만으로 가능하다. 출력에서 마지막 줄이 R=40이다. 행의 이름은 vacuum.csv 헤더를 따른다. 시간은 기하단위로 주어진다.

```powershell
g++ -O3 -march=native -std=c++17 -fno-math-errno cylinder.cpp -o cylinder.exe
.\cylinder.exe 48 0.5 0 0
.\cylinder.exe 48 0.5 0.0005 1.5
.\cylinder.exe 48 0 0.0005 1.5
```

전체 재계산과 분석은 다음 순서다. report.py는 측정 자료로 차트를 그리고 보관한 수치 해설과 합친다. 설명 및 표는 이번 실험에 맞춰 작성했으므로 입력을 바꾼 뒤에는 새 CSV를 직접 비교한다.

```powershell
python run_vacuum.py
python extra.py
python shape.py
python run_scalar.py
python run_dual.py
python run_delay.py
python match.py
python refine.py
python analyze.py
python report.py
```

## A. 원통 대칭 진공

선요소 ds² = exp(2γ−q)(−dt²+dr²) + exp(q)(dz+ωdφ)² + r² exp(−q)dφ². q=2ψ, f=Φ는 비틀림 퍼텐셜. 전자기장은 없다. 축에서 γ=0. 아래 식에서 D²는 ∂rr + ∂r/r이고 밑첨자는 미분이다.

- q_tt = D²q − exp(−2q)(f_t²−f_r²)
- f_tt = D²f + 2(q_t f_t−q_r f_r)
- γ_r = r[q_t²+q_r²+exp(−2q)(f_t²+f_r²)]/4
- 바깥 방향 순유속은 −γ_t = −r[q_t q_r+exp(−2q)f_t f_r]/2. 두 항은 각각 +와 × 편광의 기여다. 단위 축 길이당 비수정 C-에너지 γ를 사용한다. 물리적인 총질량과 구별한다. 수신기에 들어간 몫이 아닌 가상 원통면 전체를 지나는 순유속을 적분한다.
- F(x)=exp(−x²/2). r₀=12가 기본값. q=A F(r−r₀), q_t=q_r, exp(−q)f_r=B F′(r−r₀−d), f_t=f_r. A²=4E₊/(√π r₀), B²=4E×/[√π(r₀+d)]. f는 바깥에서부터 적분한다. d>0이면 탐사파가 바깥에서 출발하여 늦게 도착한다. 중심에서 짝대칭을 쓴다. 원점에서 극히 작은 가우스 꼬리가 남으므로 입력값은 격자 적분으로 재측정한다.
- 시간 RK4, 4차 중앙차분, h=1/L, dt=h/2. 축의 D²는 2∂rr. 외벽은 T+r₀+14로 정하여 계산 중 주 펄스가 도달하지 않게 했다. 에너지 적분은 공간 Simpson, 시간 사다리꼴. + 단독 축에서만 K=3 exp(2q)(q_tt+q_t²)²을 계산한다. 그 외 K 열의 0은 결측을 뜻한다.
- vacuum.csv 및 additional.csv는 각 실행마다 세 수신 반지름을 싣는다. 기본 실험 T=64, 수신 반지름 24·32·40. 장시간 T=92와 먼 거리 r₀=24, T=124, R=48·64·80 비교도 있다. extra.py와 shape.py는 cylinder.cpp에서 수신 위치 또는 출력만 바꾼 파일을 생성한다.
- vacuum_summary.csv의 gain=Fcross/inside0cross. 기준군과 T, R, L, 배경 세기·부호·위치가 같을 때만 delta_plus, delta_out, delta_left를 계산한다. 이들은 각각 + 유출, 전체 유출, 내부 잔량의 대조군 대비 차이를 최초 × 입력으로 나눈 값이다. balance=delta_out+delta_left−1, relerr=(유출+잔량−초기량)/초기량. Eend는 격자 전체, left는 수신면 안이다.
- trace_*.csv는 d=1의 주파·탐사파·동시입력 시계열이다. wave_*.csv는 R=40에서 부호가 있는 × 특성 진폭 sqrt(r/8) exp(−q)(f_t∓f_r)다. B는 바깥 방향, A는 안쪽 방향이다. shape_metrics.csv에서 탐사파 단독의 바깥 방향 파형을 기준으로 두 파형을 ±4 이내에서 시간 이동, 구간 밖을 0으로 두고 정규화한 내적의 절댓값을 최대화한다. shape_fraction=최대 상관계수², same_shape_gain=shape_fraction × 바깥 방향 에너지 비. 편광 분해와 시간 좌표를 정한 파형 비교이며 포집 효율이 아니다.

## B. 구면 대칭 붕괴

독립된 실수 무질량 스칼라장 한 개 또는 두 개가 동일한 시공간을 결정한다. 구면 대칭에서는 중력파 자유도가 없다. G=c=1, 장에는 √(4π)를 흡수했다. u는 중심 고유시간, u_B는 무한원 본디 시간. 특성 초기면 u=0에 φ=p exp[−((r−1)/0.32)²], 탐사장을 더할 때 ϕ=ε exp[−((r−a)/0.09)²]를 준다. a가 커지면 탐사장의 도착 시각과 초기 에너지가 모두 변한다.

- h=∂r(rφ), φ=평균(h), g=exp[∫₀ʳ Σ(h−φ)² dr/r], ḡ=평균(g). 평균은 0에서 r까지 반경 적분을 r로 나눈 것이다. ∂u h = [ḡ ∂r h + (g−ḡ)(h−φ)/r]/2. 장이 두 개일 때 두 방정식에서 같은 g,ḡ를 사용하며 점별 제곱은 각 장의 제곱을 합산한다.
- x=r/(r+s), s=0.5, w=h/(1−x)², I=∫₀ˣ w dx, k=(1−x)w−I/x, J=∫₀ˣ g Σk² dx. g−ḡ=(1−x)J/x, M_B=sJ(1)/(2g(1)), du_B/du=g(1). z 열은 이 시간 비율로 통상 적색편이 1+z에 해당한다. 본디 뉴스는 각 장의 ∂u_B lim(rφ)이며 질량 차분 없이 파동 방정식을 적분해 얻는다. L=Σ뉴스², Erad=∫L du_B, |R_center|=2Σ(∂u φ_center)². M_B+Erad=M₀로 독립 검산한다.
- RK4와 중심으로 향하는 4차 편향차분, 누적 Simpson 및 홀수 격자점의 3차 보간적분. Δu=1.25 s Δx/max[1,ḡ(1−x)²]. 중심에서 전진 공간차분, 무한원에서 w의 시간 변화는 0이다. 최대 2m/r>0.95 또는 급격한 적색편이가 나타나면 중단(stop=1)하고 해석에서 제외한다. 중단 조건은 사건의 지평선 판정이 아니다.
- sphere.csv는 격자별 결과다. spherical_*.csv는 N=2400에서 중단 없이 u=4에 이른 이력이다. scalar_summary.csv에서 common_E는 u_B=6.7까지 적분한 복사량으로 그 시각에 도달한 경우만 적는다. peak_window_E는 중앙 곡률 최대점 주위 폭 1/√|Rmax| 구간의 유출량이다. 각 시점의 광원뿔을 따라 본디 시간으로 연결하며 특정 위치에서 방출된 몫으로 볼 수 없다.
- dual.csv와 delay.csv는 u=4에서 끝나는 탐색 계산이다. matched_summary.csv가 같은 u_B에서 비교한 최종 검증이다. match.py는 dual.cpp에 추가 시계열 출력을 넣어 다시 실행한다. match_*.csv는 원자료다. 추가 비용 ΔM₀는 배경에 둘째 장을 넣기 전후의 초기 본디 질량 차이. 중력 결합까지 포함하므로 독립 탐사장 단독의 에너지와 다르다. gain=Eprobe/ΔM₀, total_change=두 장의 총복사량에서 배경 단독 복사량을 뺀 값. net=(total_change+left_change)/ΔM₀는 에너지 보존 검산값이다. vs_isolated는 탐사장 단독을 u=5까지 계산해 얻은 복사량에 대한 비다. 전기 생산량이 아니다.
- refine.py는 matched.cpp 실행 파일을 다시 사용해 a=1.9, p=0.27에서 격자와 반경 척도를 바꾼다. refine.csv의 relerr는 전체 질량 대신 추가량으로 정규화했다. 코드는 단위 길이와 시간 등 척도를 통일한 연구용 구현이다. 진공 조건 130회와 부호 파형 확인 12회, 스칼라장 단독 39회와 이중 장 코드 58회(대조군 및 재실행 포함)를 합해 239회다.
- T, u, u_B는 서로 다른 시간이다. 두 모형의 수치를 합산하지 않는다. 탐색한 조건 중 일부만 고해상도로 확인했고 극한이나 일반성을 증명하지 않는다.

## 원식과 참고 문헌

- [원통 대칭 계량 및 에너지, 식 13–15와 25–27](https://arxiv.org/abs/2405.04231)
- [Garfinkle, Choptuik scaling in null coordinates](https://arxiv.org/abs/gr-qc/9412008)
- [Pürrer 등, News from Critical Collapse](https://arxiv.org/abs/gr-qc/0411078)
- [Garfinkle & Duncan, Scaling of curvature in sub-critical gravitational collapse](https://arxiv.org/abs/gr-qc/9802061)
- [원래 문제의 진공 중력붕괴 연구](https://github.com/openai/math/blob/main/lean/docs/390.md)
