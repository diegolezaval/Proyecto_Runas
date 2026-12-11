/* Diagnostic independent of the open generating-function solver:
   propagate physical fluxes and their k derivatives to an exterior match. */
#include <math.h>
#include <complex.h>
typedef long double R;
typedef long double complex Z;
static Z eval(R k,int N) {
 R e=4*sinl(k/2)*sinl(k/2);
 R u=1,v=0,f=0,g=1,up=0,vp=0;
 for(int n=0;n<=N;n++){
  R x=n,J=x+1,c=2.L/3+e*(x*x+x+1.L/3);
  f-=c*u;g-=c*v;up=u;vp=v;u+=f/(J*J);v+=g/(J*J);
 }
 R x=N,y=N+1,r0=sqrtl(3*x*x+3*x+1),r1=sqrtl(3*y*y+3*y+1);
 Z z=cosl(k)+I*sinl(k);R co=creall(z);Z ik=I*cimagl(z);
 Z A=(1+co)/(6*ik);
 Z B=((2*co+(1+co)/3)*A-(1+2*co)/3+1/(3*z))/(4*ik);
 Z G=1+A/x+B/(x*x),H=z*(1+A/y+B/(y*y));
 return -(r1*v*G-r0*vp*H)/(4800*(r1*u*G-r0*up*H));
}
void control(double kk,int fac,double *dst) {
 R k=kk,eps=k/16384;
 int j=ceill(fac/k);
 Z x=eval(k,j),dx=(eval(k+eps,j)-eval(k-eps,j))/(2*eps/k);
 dst[0]=(double)creall(x);dst[1]=(double)cimagl(x);
 dst[2]=(double)creall(dx);dst[3]=(double)cimagl(dx);
}
