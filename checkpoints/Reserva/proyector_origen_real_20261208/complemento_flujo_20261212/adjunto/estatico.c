/* Evaluación estática del Green radial sin pared, con observadores congelados.
   Las series exteriores se acotan en masa.py. */
#include <stdlib.h>
#include <math.h>
#include <quadmath.h>
typedef __float128 Q;
typedef long double L;
static Q norm(Q x){return fabsq(x);}
static Q potencia(Q x,int n){Q a=1;for(int i=0;i<n;i++)a*=x;return a;}
int calculo(int M,int n,const double *src,const double *data,const double *v,const double *w,L *out,L *stats){
 if(M<n||M<3000||n>63000)return 0;
 Q *coef=calloc((size_t)(M+1)*2,sizeof(Q)),*b=calloc(M+1,sizeof(Q));
 if(!coef||!b)return 0;
 for(int t=0;t<2;t++){
  Q rho=data[t*4],no=data[t*4+1],cl=(Q)data[t*4+2]*v[t*240]/(2240.5Q*no),cr=(Q)data[t*4+3]*v[t*240+239]/(2479.5Q*no);
  Q *c=coef+t*(M+1);
  Q pow=1;
  for(int j=2239;j>=0;j--){pow*=rho;c[j]=(j+.5Q)*cl*pow;}
  for(int j=2240;j<2480;j++)c[j]=(Q)w[t*240+j-2240]*v[t*240+j-2240]/no;
  Q u=cr*rho-cl*potencia(rho,4721);
  for(int j=2480;j<=M;j++){c[j]=(j+.5Q)*u;u*=rho;}
  pow=potencia(rho,2241);
  for(int j=0;j<2480;j++){c[j]-=(j+.5Q)*cl*pow;pow*=rho;}
  Q suffix=0,aa=0,ss=0;
  for(int j=M;j>=0;j--){aa+=norm(c[j]);suffix+=c[j];if(j>0)ss+=norm(suffix);}
  stats[3*t]=aa;stats[3*t+1]=suffix;stats[3*t+2]=ss;
 }
 for(int k=0;k<6;k++){
  Q tot=0,ab=0,bb=0;
  for(int j=0;j<n;j++){
   Q y=src[(size_t)k*n+j],x=j+.5Q;
   Q mass=y*(x*x+1.Q/12)/1600;
   tot+=mass;ab+=norm(mass);b[j]=tot;bb+=norm(y);
  }
  Q z=1.Q/M,harm=z-z*z/2+z*z*z/6;
  Q q=tot*harm,obs[2]={0},ini[2]={0},q0[2]={0},mx=0;
  for(int j=M;j>=0;j--){
   Q x=j+.5Q;
   if(j<M)q+=(j<n?b[j]:tot)/((j+1.Q)*(j+1.Q));
   mx=fmaxq(mx,norm(x*q));
   if(j==2399||j==2400)q0[j-2399]=q;
   for(int t=0;t<2;t++){
    Q h=coef[t*(M+1)+j];
    obs[t]+=h*q;
    if(j<n)ini[t]+=h*src[(size_t)k*n+j];
   }
  }
  L *o=out+k*8;o[0]=tot;o[1]=mx;o[2]=ab;o[3]=bb;
  for(int j=0;j<2;j++){
   Q a=q0[j],d=src[(size_t)k*n+2399+j];
   for(int t=0;t<2;t++){Q y=v[t*240+159+j];a-=y*obs[t];d-=y*ini[t];}
   o[4+j]=a;o[6+j]=d;
  }
 }
 free(coef);free(b);return 1;
}
// Six real projected sequences evaluated at their two mass thresholds.
void historia(int n,const double *q,const double *p,const double *v,L *out){
 for(int j=0;j<2;j++){
  Q c=1-(j?10000.Q:1.Q)/2000000, s=sqrtq(1-c*c),re=1,im=0;
  Q acc[6][2]={{0}};
  for(int k=0;k<n;k++){
   for(int l=0;l<2;l++)for(int g=(j?2:0);g<(j?3:2);g++){
    size_t i=6*(size_t)k;
    Q val=(Q)q[i+3*l+g]-(Q)v[159+l]*p[i+g]-(Q)v[399+l]*p[i+g+3];
    acc[3*l+g][0]+=val*re;acc[3*l+g][1]+=val*im;
   }
   Q tmp=re*c-im*s;im=re*s+im*c;re=tmp;
  }
  for(int l=0;l<2;l++)for(int g=(j?2:0);g<(j?3:2);g++)
   for(int z=0;z<2;z++)out[2*(3*l+g)+z]=acc[3*l+g][z];
 }
}
