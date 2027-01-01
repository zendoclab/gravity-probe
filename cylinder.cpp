// 3+1 vacuum GR with two commuting Killing directions. g_zz=exp(q), f=twist.
// Build with g++ -std=c++17 -O3 cylinder.cpp -o cylinder
#include <cmath>
#include <array>
#include <vector>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
using namespace std;
struct U {double q,f,p,v;};  // q=2 psi, f=Phi, p=q_t, v=f_t
U operator+(U a,U b){return {a.q+b.q,a.f+b.f,a.p+b.p,a.v+b.v};}
U operator*(double x,U a){return {x*a.q,x*a.f,x*a.p,x*a.v};}
using V=vector<U>;
double sq(double x){return x*x;}
int L,N; double h,dt;
double dx(const V& a,int j,double U::*m){
 if(!j)return 0.;
 return L*((a[abs(j-2)].*m-a[j+2].*m)+8*(a[j+1].*m-a[j-1].*m))/12;
}
double lap(const V& a,int j,double U::*m,double d){
 double l=L*L*((-(a[abs(j-2)].*m)-a[j+2].*m)+16*(a[j+1].*m+a[abs(j-1)].*m)-30*a[j].*m)/12;
 return j?l+d*L/j:2*l;
}
void step(const V& a,V& out,V& acc,const V& old,int k){
 for(int j=0;j<N-1;j++){
  auto [q,f,p,v]=a[j];
  double r=dx(a,j,&U::q),s=dx(a,j,&U::f);
  U b={p,v,lap(a,j,&U::q,r)-exp(-2*q)*(v*v-s*s),lap(a,j,&U::f,s)+2*(p*v-r*s)};
  if(k==1)acc[j]=b;
  else acc[j]=acc[j]+((k==4)?1.:2.)*b;
  out[j]=(k==4)? old[j]+(dt/6)*acc[j] : old[j]+(k==3?dt:0.5*dt)*b;
 }
}
array<double,2> energy(const V&a,int n){
 double ep=0,ex=0;
 for(int j=1;j<=n;j++){
  auto [q,f,p,v]=a[j];
  double d=h*h*j*(j==n?1:j%2?4:2)/12;
  ep+=d*(p*p+sq(dx(a,j,&U::q)));
  ex+=d*exp(-2*q)*(v*v+sq(dx(a,j,&U::f)));
 }
 return {ep,ex};
}
// waveform width=1, Gaussian derivative. Input is specified in an orthonormal frame in target space.
// Each null ingoing field has the specified C-energy independently, including for overlapping packets.
int main(int argc,char**argv){
 if(argc<5)return 2;
 L=atoi(argv[1]);double mainE=atof(argv[2]),seed=atof(argv[3]),delay=atof(argv[4]);
 int T=argc>5?atoi(argv[5]):64;double sign=argc>6?atof(argv[6]):1.;
 int origin=argc>7?atoi(argv[7]):12;
 h=1./L;dt=h/2; N=(T+origin+14)*L;
 const int rs[]={24,32,40};
 V a(N+1),b(N+1),c(N+1),d(N+1);
 auto F=[](double u){return exp(-.5*u*u);};
 double amp=sign*sqrt(mainE*4/(sqrt(acos(-1.))*origin)),samp=sqrt(seed*4/(sqrt(acos(-1.))*(origin+delay)));
 auto fd=[&](double r){double u=r-origin;return -samp*(u-delay)*F(u-delay)*exp(amp*F(u));};
 // integrate f from spatial infinity with fourth-order quadrature
 double val=0;
 for(int j=N-2;j>=0;--j){
  double r=j*h,u=r-origin;
  val-=h*(fd(r)+4*fd(r+.5*h)+fd(r+h))/6;
  a[j]={amp*F(u),val,-amp*u*F(u),fd(r)};
 }
 auto [ep,ex]=energy(a,N-2);double kmax=0,tk=0;
 // only for the probe-free background, analytic axis formula uses regular elementary flatness
 array<double,3> fp{},fx{},lp{},lx{},peak{},pt{};
 array<double,3> ib{},ix{};
 for(int i=0;i<3;i++){auto e=energy(a,rs[i]*L);ib[i]=e[0];ix[i]=e[1];}
 for(int n=0;n<=2*L*T;n++){
  double t=n*dt;
  if(seed==0){
   double K=3*exp(2*a[0].q)*sq(lap(a,0,&U::q,0)+sq(a[0].p));
   if(K>kmax){kmax=K;tk=t;}
  }
  for(int i=0;i<3;i++){
   int j=rs[i]*L; auto [q,f,p,v]=a[j];
   double A=-0.5*rs[i]*p*dx(a,j,&U::q);
   double B=-0.5*rs[i]*exp(-2*q)*v*dx(a,j,&U::f);
   if(!isfinite(A+B+a[0].q)){fprintf(stderr,"unstable\n");return 3;}
   if(n){fp[i]+=.5*dt*(A+lp[i]);fx[i]+=.5*dt*(B+lx[i]);}
   lp[i]=A;lx[i]=B;if(A+B>peak[i]){peak[i]=A+B;pt[i]=t;}
   if(argc>8 && n%(L/8)==0)printf("trace,%.12g,%d,%.12g,%.12g,%.12g,%.12g\n",t,rs[i],A,B,fp[i],fx[i]);
  }
  if(n==2*L*T)break;
  step(a,b,d,a,1);step(b,c,d,a,2);step(c,b,d,a,3);step(b,a,d,a,4);
 }
 auto eend=energy(a,N-2);
 for(int i=0;i<3;i++){
  auto [rp,rx]=energy(a,rs[i]*L);
  printf("row,%d,%.12g,%.12g,%.8g,%d,%g,%d,%d,%.16g,%.16g,%.16g,%.16g,%.16g,%.16g,%.16g,%.16g,%.12g,%.12g,%.12g,%.12g,%.16g,%.16g\n",
   L,mainE,seed,delay,T,sign,origin,rs[i],ep,ex,ib[i],ix[i],fp[i],fx[i],rp,rx,peak[i],pt[i],kmax,tk,eend[0],eend[1]);
 }
}
