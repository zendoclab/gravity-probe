// Characteristic evolution for the spherical Einstein-massless-scalar system.
// sqrt(4pi) absorbed into phi; r=s*x/(1-x); h=d_r(r phi); w=h/(1-x)^2.
#include <cmath>
#include <vector>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
using namespace std;
struct Pair{double a,b;}; // Two independent massless fields sharing a fully dynamic geometry
Pair operator+(Pair x,Pair y){return {x.a+y.a,x.b+y.b};}
Pair operator-(Pair x,Pair y){return {x.a-y.a,x.b-y.b};}
Pair operator*(double a,Pair x){return {a*x.a,a*x.b};}
Pair operator-(Pair x){return {-x.a,-x.b};}
Pair operator*(Pair x,double a){return a*x;}
void operator+=(Pair& x,Pair b){x=x+b;}
Pair operator/(Pair x,double a){return (1/a)*x;}
double sq(Pair x){return x.a*x.a+x.b*x.b;}
using W=vector<Pair>;using V=vector<double>;
int N; double s,dx;
W I,K;V g,J,F,X,Y;
double sq(double x){return x*x;}
template<class T>void integral(const T& f,T& a){
 a[0]={}; double c=dx/3;
 for(int i=2;i<=N;i+=2){
   a[i]=a[i-2]+c*(f[i-2]+4*f[i-1]+f[i]);
   a[i-1]=(i<N)?a[i-2]+c*(9*f[i-2]+19*f[i-1]-5*f[i]+f[i+1])/8:
       a[i]-c*(9*f[i]+19*f[i-1]-5*f[i-2]+f[i-3])/8;
 }
}
struct D{double M,z,R;Pair news;double cfl,C;};
D rhs(const W&w,W& b){
 integral(w,I);
 for(int i=1;i<=N;i++){
    K[i]=Y[i]*w[i]-I[i]/X[i]; F[i]=Y[i]*sq(K[i])/X[i];
 }
 F[0]=0;K[0]={}; integral(F,g);
 if(g[N]>15||!isfinite(g[N])) return {0,1e9,0,{},0,1};
 for(int i=0;i<=N;i++){g[i]=exp(g[i]);F[i]=g[i]*sq(K[i]);}
 integral(F,J);
 double cfl=1,compact=0;Pair nu={};
 // fourth-order inward-biased derivative. The center is an outflow endpoint.
 b[0]=(N*(-25*w[0]+48*w[1]-36*w[2]+16*w[3]-3*w[4])/12-2*w[0])/(2*s);
 for(int i=1;i<N;i++){
   double x=X[i],y=Y[i],G=y*J[i]/x,gb=g[i]-G;
   cfl=max(cfl,gb*y*y); compact=max(compact,G/g[i]);
   Pair dw=i<N-2?N*(-3*w[i-1]-10*w[i]+18*w[i+1]-6*w[i+2]+w[i+3])/12:
             i==N-2?N*(w[i-2]-8*w[i-1]+8*w[i+1]-w[i+2])/12:
             N*(-w[i-3]+6*w[i-2]-18*w[i-1]+10*w[i]+3*w[i+1])/12;
   b[i]=(gb*(y*y*dw-2*y*w[i])+G*K[i]/x)/(2*s);
   nu=nu+(i%2?4:2)*G*I[i]/(x*x);
 }
 b[N]={};
 // news from integral of wave equation, without differentiating Bondi mass
 return {s*J[N]/(2*g[N]),g[N],2*sq(b[0]),-.5*(w[0]+nu*dx/3)/g[N],cfl,compact};
}
int main(int argc,char**argv){
 if(argc<7) return 2;
 N=atoi(argv[1]);double p=atof(argv[2]);s=argc>3?atof(argv[3]):.5;
 double T=argc>4?atof(argv[4]):4.0;
 dx=1./N;I.resize(N+1);K.resize(N+1);for(auto m:{&g,&J,&F,&X,&Y})m->resize(N+1);
 double eps=atof(argv[5]),a=atof(argv[6]);double sig=.09;
 W w(N+1),temp(N+1),b(N+1),c(N+1),d(N+1),e(N+1);
 for(int i=0;i<=N;i++){
  double x=X[i]=double(i)/N,y=Y[i]=double(N-i)/N;
  if(i<N){double r=s*x/y;
   w[i].a=p*exp(-sq((r-1)/.32))*(1-2*r*(r-1)/sq(.32))/sq(y);
   w[i].b=eps*exp(-sq((r-a)/sig))*(1-2*r*(r-a)/sq(sig))/sq(y);}
 }
 double probe=0,u=0,B=0,E=0,M0=0,Rmax=0,Lmax=0,Cmax=0,Zmax=0,err=0,m=0,rtime=0;int status=0;
 for(int iter=0;iter<80*N;iter++){
  auto t=rhs(w,b); if(!iter)M0=t.M;
  if(t.z>1e4||t.C>.95){status=1;break;}
  m=t.M;Cmax=max(Cmax,t.C);Zmax=max(Zmax,t.z);
  if(t.R>Rmax){Rmax=t.R;rtime=u;}
  Lmax=max(Lmax,sq(t.news));err=max(err,abs(M0-t.M-E)/M0);
  if(argc>7)printf("time,%.12g,%.12g,%.12g,%.12g,%.12g,%.12g,%.12g,%.12g\n",u,B,t.M,t.R,t.z,sq(t.news),E,t.C);
  if(u>=T-1e-13)break;
  double du=min(T-u,1.25*dx*s/t.cfl);
  for(int i=0;i<=N;i++)temp[i]=w[i]+du*b[i]*.5;
  auto t2=rhs(temp,c);
  for(int i=0;i<=N;i++)temp[i]=w[i]+du*c[i]*.5;
  auto t3=rhs(temp,d);
  for(int i=0;i<=N;i++)temp[i]=w[i]+du*d[i];
  auto t4=rhs(temp,e);
  if(max({t2.z,t3.z,t4.z})>1e6){status=1;break;}
  for(int i=0;i<=N;i++)w[i]+=du*(b[i]+2*c[i]+2*d[i]+e[i])/6;
  B+=du*(t.z+2*t2.z+2*t3.z+t4.z)/6;
  E+=du*(t.z*sq(t.news)+2*t2.z*sq(t2.news)+2*t3.z*sq(t3.news)+t4.z*sq(t4.news))/6;
  probe+=du*(t.z*sq(t.news.b)+2*t2.z*sq(t2.news.b)+2*t3.z*sq(t3.news.b)+t4.z*sq(t4.news.b))/6;
  u+=du;
 }
 if(!status&&u<T-1e-10)status=2;
 printf("row,%d,%.15g,%.6g,%d,%.12g,%.12g,%.12g,%.12g,%.12g,%.12g,%.12g,%.12g,%.12g,%.12g,%.12g,%.12g,%.12g,%.12g\n",N,p,s,status,u,B,M0,m,E,Rmax,rtime,Lmax,Cmax,Zmax,err,eps,a,probe);
}
