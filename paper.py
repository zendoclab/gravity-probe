"""Render the preprint and regenerate all its figures directly from the archive."""
from check import series, read, load_s, np, Path
import io, matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
fontdir=Path(mpl.get_data_path())/'fonts/ttf'
for name,f in [('body','DejaVuSerif'),('sans','DejaVuSans'),('heavy','DejaVuSans-Bold'),('bold','DejaVuSerif-Bold')]:
    fm.registerFont(TTFont(name,str(fontdir/(f+'.ttf'))))
W,H=595.28,841.89
X=49; A=W-2*X
ink='#142D42';teal='#00756E';muted='#435D70';grey='#D8E4E9';paper='#EFF6F6';red='#B34E28'
doi='10.5281/zenodo.25869731'
site='https://gravity-probe.pages.dev/'
git='https://github.com/zendoclab/gravity-probe'
title='Probe amplification and energy balance in cylindrical vacuum waves and spherical scalar collapse'
c=Canvas('GravityProbe.pdf',pagesize=(W,H),invariant=1)
c.setAuthor('zendoc');c.setTitle(title);c.setSubject('Numerical relativity • Exploratory preprint')
def label(x,t,s,size=10,f='sans',color=ink,side='left',url=None):
    w=fm.stringWidth(s,f,size)
    if side=='right': x-=w
    if side=='center': x-=w/2
    assert x>=X-2 and x+w<W-X+2,(x,s,w)
    c.setFillColor(HexColor(color));c.setFont(f,size);c.drawString(x,H-t,s)
    if url:c.linkURL(url,(x,H-t-3,x+w,H-t+size))
def line(t):
    c.setStrokeColor(HexColor(grey));c.setLineWidth(.7);c.line(X,H-t,W-X,H-t)
def rect(t,h,color):
    c.setFillColor(HexColor(color));c.rect(X,H-t-h,A,h,stroke=0,fill=1)
def page(n,tag,headline=None):
    global y
    c.bookmarkPage(str(n));c.addOutlineEntry(headline or title,str(n))
    label(X,36,'NUMERICAL RELATIVITY     /     GRAVITY PROBE',8.3,'heavy',teal)
    label(W-X,36,tag.upper(),8.3,'sans',muted,'right');line(47)
    line(790);label(X,808,'zendoc     •     1 January 2027     /     v1.0',8,'sans',muted)
    label(W/2,808,doi,8,'sans',teal,'center','https://doi.org/'+doi)
    label(W-X,808,f'{n:02d}   /   06',8.5,'heavy',muted,'right')
    y=63
    if headline:
        label(X,y+20,headline,19,'bold');y+=36
def end():
    print('Last block ends at',round(y,1))
    assert y<789,y
    c.showPage()
def p(s,sz=10.35,gap=9,f='body',color=ink):
    global y
    q=Paragraph(s,ParagraphStyle('p',fontName=f,fontSize=sz,leading=sz*1.405,textColor=HexColor(color)))
    _,h=q.wrap(A,800);q.drawOn(c,X,H-y-h);y+=h+gap
def sub(s):
    global y
    label(X,y+14,s,12,'heavy',teal);y+=23
def eq(*rows):
    global y
    rect(y,len(rows)*18+11,paper)
    for i,s in enumerate(rows):label(X+12,y+17+i*18,s,10.2,'sans')
    y+=len(rows)*18+21
def tab(headers,rows,spans,height=22,sz=9):
    global y
    assert abs(sum(spans)-1)<.0001
    for i,row in enumerate([headers]+rows):
        rect(y,height,ink if not i else (paper if i%2 else '#FFFFFF'))
        x=X
        for j,(s,w) in enumerate(zip(row,spans)):
            font='sans' if i else 'heavy'
            assert fm.stringWidth(s,font,sz)<w*A-8,(s,sz,w*A)
            label(x+(w*A-7 if j else 7),y+height/2+sz*.35,s,sz,font,'#FFFFFF' if i==0 else ink,'right' if j else 'left')
            x+=w*A
        y+=height
    line(y);y+=10
def fig(fig,height,caption):
    global y
    buf=io.BytesIO();fig.savefig(buf,format='png',dpi=270,facecolor='white');plt.close(fig);buf.seek(0)
    c.drawImage(ImageReader(buf),X,H-y-height,A,height)
    y+=height+4;p(caption,8.6,12,'sans',muted)
def axes(height,n=1):
    mpl.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':grey,'axes.labelcolor':ink,'ytick.color':muted,'xtick.color':muted,'font.size':8.7,'font.family':'DejaVu Sans'})
    f,ax=plt.subplots(1,n,figsize=(A/72,height/72),layout='constrained')
    for a in np.atleast_1d(ax):
        a.grid(axis='y',color=grey,lw=.6);a.tick_params(length=0,pad=4);a.set_axisbelow(True)
    return f,ax
def ref(i,s,url):
    global y
    label(X,y+10,str(i).zfill(2),9,'heavy',teal)
    q=Paragraph(s,ParagraphStyle('b',fontName='sans',fontSize=8.9,leading=12.5,textColor=HexColor(ink)))
    _,h=q.wrap(A-26,800);q.drawOn(c,X+26,H-y-h);c.linkURL(url,(X,H-y-h-2,W-X,H-y));y+=h+7
page(1,'Research preprint    /    not peer reviewed')
for s in ['Probe amplification and energy','balance in cylindrical vacuum waves','and spherical scalar collapse']:
    label(X,y+24,s,22.4,'bold');y+=30
y+=10;label(X,y+12,'zendoc',11.5,'heavy',teal);label(W-X,y+12,'Independent researcher     •     1 January 2027',9.4,'sans',muted,'right');y+=32
sub('Abstract')
p('How much of an intense local gravitational event reaches a distant observer? We test three diagnostics separately in two symmetry reductions of general relativity. In a spherical one-field sequence the peak central Ricci magnitude grows by a factor of 11.32 between two nearby amplitudes. Energy radiated by a common Bondi time rises by 0.329%, close to the 0.328% change in initial mass. Peak luminosity falls by 44.7%.')
p('A second experiment injects a weak, distinguishable probe. For cylindrical vacuum waves, a representative cross-polarization flux carries 4.475 times its initial channel energy through a finite cylinder. For two massless scalar fields in spherical symmetry, radiation in the second field reaches 9.325 times the incremental initial Bondi mass. In both cases the background channel loses nearly the corresponding excess. We report matched controls, finite-time remainders, grid checks and an outgoing waveform comparison. These finite simulations quantify redistribution in selected channels. They do not establish singularity formation or energy extraction by a device.')
sub('One added unit, two different energy accounts')
tab(['Experiment','Probe','Background Δ','Total out Δ','Remainder Δ'],[
['Vacuum cylinder','4.474753','−3.475129','0.999625','+0.000376'],
['Two scalar fields','9.324967','−8.324935','1.000032','−0.000069']],[.244,.148,.209,.187,.212],25,9)
p('Table 1. Each row uses its own input unit. Probe plus background change gives the total radiated difference. Adding the remainder difference recovers one input unit up to discretization and rounding. Pages 3 and 5 specify the two denominators.',8.7,15,'sans',muted)
sub('Question and scope')
p('A curvature maximum samples a small neighborhood. A radiative energy integral accumulates flux over an observation interval and surface. A receiver introduces a third operation, coupling that radiation to matter. The computations below address the first two operations and one measure of waveform fidelity. All scales are internal to the specified initial data.')
y+=4
label(X,y+12,'Interactive figures  ↗',9,'heavy',teal,url=site);label(X+165,y+12,'Code and data  ↗',9,'heavy',teal,url=git);label(W-X,y+12,'DOI  '+doi,9,'heavy',teal,'right','https://doi.org/'+doi);y+=22
end()
page(2,'01    /    Vacuum model','1    A weak orthogonal polarization')
p('Nonlinear mixing of cylindrical gravitational-wave polarizations has long been studied, including as a gravitational analogue of Faraday rotation [1]. We use the vacuum specialization of the cylindrical wave-map formulation [2]. Our diagnostic compares the flux in each fixed channel against a run in which the second pulse is absent. The channel split depends on the chosen field basis.')
sub('Geometry and equations')
p('Let t and r denote cylindrical time and radius. The two Killing directions are axial z and azimuthal θ. With q twice the usual metric potential and f the twist potential dual to ω, the line element and reduced equations are')
eq('ds² = exp(2γ − q)(−dt² + dr²) + exp(q)(dz + ω dθ)² + r² exp(−q) dθ²,',
   'qₜₜ = Dq − exp(−2q)(fₜ² − fᵣ²),       fₜₜ = Df + 2(qₜ fₜ − qᵣ fᵣ),',
   'D = ∂²/∂r² + (1/r) ∂/∂r.')
p('We adopt the additive γ convention for cylindrical C-energy with γ(t,0) = 0. Its radial density and outward flux at the measurement cylinder are')
eq('γᵣ = (r/4) [qₜ² + qᵣ² + exp(−2q)(fₜ² + fᵣ²)],',
   '−γₜ = −(r/2) [qₜ qᵣ + exp(−2q) fₜ fᵣ].')
p('The first term in each bracket defines the plus channel and the second the cross channel. Integrating −γₜ at radius R through T gives signed fluxes F₊ and F×. Integrating γᵣ from 0 to R at T gives the remainder H. These are cylindrical quantities per axial convention. There is no conversion to a total energy for a localized three-dimensional source.')
sub('Initial conditions')
p('Take F(x) = exp(−x²/2), launch radius r₀ = 12 and x = r − r₀. At t = 0 set q = A F(x), qₜ = qᵣ, exp(−q) fᵣ = B F′(x − d) and fₜ = fᵣ. We integrate f from the exterior. For positive A and B the nominal normalizations are')
eq('A² = 4 E₊ / (√π r₀),       B² = 4 E× / [√π (r₀ + d)],       E₊ = 0.5,       E× = 0.0005.')
p('The amplitudes use full-line Gaussian moments. The numerical denominator S is the actual initial cross energy inside R. Increasing d starts the probe farther out, changing its arrival and radial scale. This family does not impose a pure temporal translation.')
sub('Matched controls and evolution')
p('The background run has B = 0 and the same A, grid, T and R. The axis uses even extension and D → 2∂²/∂r². Centered fourth-order differences and classical RK4 use spacing 1/L and time step 1/(2L). The outer grid reaches T + r₀ + 14. Simpson integration in radius and trapezoidal integration in time provide separate checks on the budget.')
end()
page(3,'02    /    Polarization flux','2    Gain depends on pulse separation')
p('For any quantity X let ΔX denote the joint run minus its matched background. The background has zero cross flux. The gain and the normalized discrepancy are')
eq('G× = F× / S,       δ = G× + ΔF₊ / S + ΔH / S − 1.')
f,ax=axes(178)
d,g,b,z=series().T
ax.axhline(1,color=muted,ls='--',lw=.9)
ax.plot(d,g,'o-',color=teal,ms=3.1,lw=1.5)
ax.set(xlabel='Initial radial offset d  (pulse widths)',ylabel='Cross-channel gain',xlim=(-4.15,4.15),ylim=(0,5.15),xticks=range(-4,5))
for x,t,xy in [(.25,'0.219',(-1.65,.26)),(1.55,'4.490',(2.5,4.37))]:
    v=g[d==x][0];ax.scatter([x],[v],s=25,c=red,zorder=5)
    ax.annotate(t,(x,v),xytext=xy,color=red,weight='bold',arrowprops=dict(arrowstyle='-',color=red))
fig(f,178,'Figure 1. All 44 sampled offsets at L = 48, R = 40 and T = 64. Lines guide the eye. The dashed line indicates one unit of cross energy. The sample is denser near the two extrema.')
p('The smallest sampled gain is 0.218766 at d = 0.25. The largest is 4.490370 at d = 1.55. We use d = 1.5 for the resolution test because the same configuration is available at three spacings. At L = 96 the integrated cross flux is 0.00223738, while the plus flux drops by about 0.00173756 relative to the control.')
tab(['L','G×','ΔF₊ / S','ΔH / S','Residual δ'],[
['24','4.474767','−3.475116','0.00037555','+2.63 × 10⁻⁵'],
['48','4.474754','−3.475128','0.00037555','+1.65 × 10⁻⁶'],
['96','4.474753','−3.475129','0.00037555','+1.04 × 10⁻⁷']],[.09,.18,.22,.24,.27])
p('Table 2. Fixed d = 1.5. The largest absolute single-run imbalance across all 390 cylinder readouts is 3.51 × 10⁻⁷ or less in units of the full initial interior energy. The smaller denominator S in δ makes Table 2 a more sensitive test.',8.6,11,'sans',muted)
sub('How much of the outgoing waveform survives?')
p('At R = 40 we compare the signed outgoing characteristic b = √(R/8) exp(−q)(fₜ − fᵣ) in a joint run and an isolated-probe run. The maximum absolute normalized inner product over shifts up to four time units is 0.80686 (L = 48, d = 1.5). We zero-pad the two records and use the full norms. The best shift has magnitude 0.47917.')
p('Its square is 0.65103. Multiplying by the outgoing squared-norm ratio of 4.47638 yields 2.91425 in the shifted template. That projection uses one outgoing component, whereas G× also deducts inward flux. Neither diagnostic specifies a collector or its efficiency.')
end()
page(4,'03    /    Spherical model','3    Curvature and distant luminosity')
p('In spherical symmetry the radiation is scalar. The model has no gravitational-wave polarization. It allows us to follow a regular center and future null infinity on the same outgoing cones [3, 4]. Subcritical curvature scaling is well studied [5]. We compare finite runs without fitting an exponent or locating a critical solution.')
sub('Characteristic evolution')
p('Set G = c = 1 and absorb √(4π) into each real massless field φᵢ. With central proper time u, define hᵢ = ∂ᵣ(rφᵢ). A bar means the radial average from 0 to r, so φᵢ is the average of hᵢ. Both fields source the same metric, with g(u,0) = 1.')
eq('ds² = −g ḡ du² − 2g du dr + r² dΩ²,       ∂ᵣ log g = Σᵢ (hᵢ − φᵢ)² / r,',
   '2 ∂ᵤ hᵢ = ḡ ∂ᵣ hᵢ + (g − ḡ)(hᵢ − φᵢ) / r,       duᴮ / du = g(u,∞).')
p('We set Bondi time uᴮ to zero on the initial cone. The Misner–Sharp mass satisfies 2m/r = 1 − ḡ/g, with Bondi limit M. The news Nᵢ is the Bondi-time derivative of the limit of rφᵢ. The code evaluates news from the field equation independently of the mass difference. At the center regularity gives the absolute Ricci scalar below.')
eq('|ℛ| = 2 Σᵢ (∂ᵤ φᵢ)²   at r = 0,       L = Σᵢ Nᵢ²,       Eᵢ = ∫ Nᵢ² duᴮ,       M + Σᵢ Eᵢ = M₀.')
sub('Single-field experiment')
p('Start with φ₁ = p exp[−((r − 1)/0.32)²] and φ₂ = 0 on u = 0. The two pulses below refer to separate runs. We compare cumulative energy at uᴮ = 6.7 and maxima over each record through u = 4. Both luminosity peaks occur before the common cutoff.')
tab(['p','M₀','Peak |ℛ|','Peak L','E₁(6.7)'],[
['0.2695','0.135925','1,138.99','0.298142','0.135912'],
['0.2699','0.136282','5,681.22','0.287291','0.136269'],
['0.2700','0.136371','12,892.92','0.164898','0.136359']],[.15,.2,.22,.2,.23])
p('Table 3. N = 2,400 radial intervals. Curvature is expressed in inverse squared length units with the main launch radius set to unity. Luminosity is energy per unit Bondi time.',8.7,10,'sans',muted)
p('From the first row to the last, peak curvature rises 11.32-fold and the luminosity peak falls to 55.31% of its former value. Both runs radiate about 99.99% of their own initial mass by this cut. The modest absolute energy difference is therefore expected from the initial masses. The shift in peak luminosity contains additional timing information.')
p('The p = 0.2701 runs trigger a numerical stop. Stopped trajectories are excluded. A compactness or redshift cutoff cannot by itself establish a horizon or divergence.')
end()
page(5,'04    /    Bondi balance','4    Adding a second scalar field')
p('Add φ₂ = ε exp[−((r − a)/0.09)²] with ε = 0.001. We selected a = 1.9 after inspecting a radius scan. Changing a also changes the initial mass of the probe. We therefore normalize by D = M₀(joint) − M₀(background) for each pair. The two fields interact only through the metric. Rotating the field basis changes the allocation of radiated energy.')
eq('G₂ = E₂ / D,       δ = (E₂ + ΔE₁ + ΔM) / D − 1.')
f,ax=axes(148,2)
for t,hue in [(.2695,red),(.27,teal)]:
    r=load_s(t)
    for j,k in enumerate(['abs_R','L']):
        ax[j].plot(r['ub'],r[k],color=hue,lw=1.25,label=f'p = {t:.4f}')
for j,q in enumerate(ax):
    q.set_xlim(5.10,5.86);q.set_xlabel('Bondi time');q.set_ylabel(['Central |ℛ|','Scalar luminosity'][j])
    q.set_ylim(bottom=0);q.tick_params(labelsize=7.8)
ax[0].legend(fontsize=7.5,frameon=False,loc='upper left',handlelength=1)
fig(f,148,'Figure 2. The one-field controls from Table 3, aligned by the Bondi time of each outgoing cone. The two panels have independent vertical scales. A narrow central peak need not yield a large luminosity peak.')
sub('A matched comparison at a fixed observation time')
p('For p = 0.27 and N = 2,400 we interpolate each record to uᴮ = 7.5. In units of 10⁻⁶, D = 21.56972, E₂ = 201.13692, ΔE₁ = −179.56651 and ΔM = −0.00149. Thus the extra radiated energy is 21.57041. The second field carries 0.147% of the combined initial mass. Its large ratio reflects a small denominator and a change in the background output.')
tab(['N','Map s','G₂','Residual δ','Peak |ℛ|, joint'],[
['1,200','0.5','9.321254','−8.28 × 10⁻⁴','13,189.70'],
['2,400','0.5','9.324967','−3.71 × 10⁻⁵','13,183.85'],
['4,800','0.5','9.325050','−1.82 × 10⁻⁶','13,183.74'],
['2,400','0.8','9.324616','−2.83 × 10⁻⁴','13,183.11']],[.13,.13,.195,.25,.295])
p('Table 4. The last row changes the radial map. The normalized residual is relative to added mass, making it sensitive to subtraction error. The last digits of G₂ vary with grid and mapping.',8.6,10,'sans',muted)
p('Normalizing instead by energy radiated by the isolated probe through its own u = 5 gives 7.98859, a different comparison. Halving ε gives G₂ = 9.35959 at uᴮ = 7.5. At the earlier cut uᴮ = 6 and ε = 0.001, the gains are 1.709, 4.765 and 9.325 for p = 0.25, 0.2695 and 0.27. These selected values do not establish a universal trend.')
end()
page(6,'05    /    Interpretation','5    What the experiments establish')
p('The common result is a redistribution test. An observer sensitive to a single channel could see a large increase while the total energy received from the pair of runs changes only by the added input, after accounting for the remainder. The vacuum case concerns polarization flux through a cylinder. The spherical case concerns scalar radiation at null infinity. Their gains have different definitions and cannot be ranked as efficiencies.')
p('No singular boundary was reached or used as an energy source. There is no rotating black hole, material absorber, energy-storage cycle or calculation of backreaction from a receiver. Predicting useful work would require a coupling model, a capture surface and the cost of preparing and restoring the background. A test in less symmetric geometry would also require a new radiation and polarization prescription.')
sub('Numerical details and limits')
p('For the spherical solver x = r/(r + s), wᵢ = hᵢ/(1 − x)². We integrate the radial constraints by cumulative Simpson quadrature with cubic partial panels and evolve wᵢ with a fourth-order biased stencil and RK4. The nominal step is 1.25 s Δx divided by the larger of unity and the grid maximum of ḡ(1 − x)². The endpoint at x = 1 is fixed. We stop for 2m/r above 0.95 or excessive metric growth. We vary resolution for selected runs only. The samples were chosen adaptively. They provide neither statistical uncertainty bounds nor a proof of convergence near a singular limit.',9.88)
sub('Reproduction and authorship')
p('The archive records 239 evolutions including controls and repeats. Run check.py to reconstruct the main comparisons from the supplied outputs. The accompanying README lists the full C++17 and Python workflow. A same-environment rerun of the 11 matched runs, four refinement runs and one high-resolution cylindrical case reproduced the archived results. No independent implementation was tested.',9.75)
p('The author proposed the physical question and directed the investigation. OpenAI ChatGPT with Codex assisted with model selection, implementation, execution, analysis, figures and manuscript preparation. This exploratory preprint has not undergone peer review.',9.75)
label(X,y+9,'Source and data   ↗   github.com/zendoclab/gravity-probe',8.5,'heavy',teal,url=git)
label(W-X,y+9,'gravity-probe.pages.dev   ↗',8.5,'heavy',teal,'right',site);y+=22
sub('References')
ref(1,'T. Piran and P. N. Safier (1985). A gravitational analogue of Faraday rotation. Nature 318, 271–273. doi:10.1038/318271a0.','https://doi.org/10.1038/318271a0')
ref(2,'T. Mishima and S. Tomizawa (2024). Nonlinear dynamics driving the conversion of gravitational and electromagnetic waves in cylindrically symmetric spacetime. arXiv:2405.04231.','https://arxiv.org/abs/2405.04231')
ref(3,'D. Garfinkle (1995). Choptuik scaling in null coordinates. Physical Review D 51, 5558–5561. doi:10.1103/PhysRevD.51.5558.','https://doi.org/10.1103/PhysRevD.51.5558')
ref(4,'M. Pürrer, S. Husa and P. C. Aichelburg (2005). News from critical collapse. Bondi mass, tails and quasinormal modes. Physical Review D 71, 104005. doi:10.1103/PhysRevD.71.104005.','https://doi.org/10.1103/PhysRevD.71.104005')
ref(5,'D. Garfinkle and G. C. Duncan (1998). Scaling of curvature in sub-critical gravitational collapse. Physical Review D 58, 064024. doi:10.1103/PhysRevD.58.064024.','https://doi.org/10.1103/PhysRevD.58.064024')
end()
c.save()
