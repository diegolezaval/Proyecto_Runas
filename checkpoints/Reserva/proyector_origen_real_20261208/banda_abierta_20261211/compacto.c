/* Polynomial residual enclosure for the corrected radial FV Jacobi matrix.
 * Long geometric arm is not truncated here; its outer moments are added analytically.
 */
#include <math.h>
#include <quadmath.h>
typedef __float128 Q;
#include <float.h>
#include <stddef.h>
#include <stdlib.h>
#include <string.h>
#define P 5
#define M 6
#define DISK 2.L
#define U 0x1p-55L
typedef long double R;
#define MAX(a,b) fmaxl(a,b)
static R nrm(const R *p){R s=0; for(int i=P;i>=0;i--)s=s*DISK+fabsl(p[i]);return s*(1+U);}
static R rr(R a,R b,R c,R x,R p,R q,R r,R top) {
 return U*(fabsl(a)*p+(fabsl(b)+DISK*x)*q+fabsl(c)*r)+top*x*64;
}
static void bump(R *c,const R *p,R w){for(int i=0;i<=P;i++)c[i]+=p[i]*w;}
static void step(R *r,const R *q,const R *p,R a,R d,R b,R x,R f){
 r[0]=(a*p[0]+d*q[0]+f)*b;
 for(int i=1;i<=P;i++) r[i]=(a*p[i]+d*q[i]+x*q[i-1])*b;
}
/* w(4,N): physical faces L,R, short full weights, long finite left/collar.
 * src(12,G): symmetric filtered inputs, includes any zero padding.
 * out(2,5,M): rows p,s (s scaled by 1600), four contractions and Pb separate.
 */
int compact(int N,int G,const R *sc,const R *c,const R *a,const R *w,
 const R *src,const R *source_l1_error,R *bas,R *pend,R *packed,R *data) {
 R lam=sc[0],x=sc[1];
 R *metric=calloc(N+1,sizeof(R));
 if(!metric)return 0;
 R p[M]={1},pm[M]={0},pn[M]={0},s[M]={0},sm[M]={0},sn[M]={0};
 R ferr=0,ferrG=0,proj[4]={0},perr[4]={0},pnorm[12]={0},pberr[12]={0};
 for(int j=0;j<=N;j++){
  R m=nrm(p)+nrm(s);metric[j]=m;
  R fj=ferr*(1+U*N)*2+U;
  if(!(fj<.1L)){free(metric);return -1;}
  R ej=fj*(1+4*fj)+U; // >= expm1(fj/(1-fj)) for 0<=fj<.1
  if(j<G)ferrG=fj;
  if(j<N){
   for(int b=0;b<4;b++){R z=w[(size_t)b*N+j];bump(bas+b*M,p,z);bump(bas+(4+b)*M,s,z);proj[b]+=fabsl(z)*m;perr[b]+=fabsl(z)*m*ej;}
   if(j<G)for(int b=0;b<12;b++){R z=src[(size_t)b*G+j];bump(packed+b*M,p,z);pnorm[b]+=fabsl(z)*m;pberr[b]+=fabsl(z)*m*ej;}
  }
  if(j==N){
   for(int z=0;z<M;z++){pend[z]=p[z];pend[M+z]=p[z]-pm[z];pend[2*M+z]=s[z];pend[3*M+z]=s[z]-sm[z];}
   break;
  }
  R d=lam-c[j],v=1/a[j+1];
  step(pn,p,pm,-a[j],d,v,x,0);
  step(sn,s,sm,-a[j],d,v,x,j==0?1600.L:0.L);
  R re=rr(a[j+1],d,a[j],x,nrm(pn),nrm(p),nrm(pm),fabsl(p[P]))
      +rr(a[j+1],d,a[j],x,nrm(sn),nrm(s),nrm(sm),fabsl(s[P]));
  if(j==0)re+=1600*U;
  ferr+=m*re/1600;
  memcpy(pm,p,sizeof p);memcpy(p,pn,sizeof p);memcpy(sm,s,sizeof s);memcpy(s,sn,sizeof s);
 }
 // Telescoping determinant defect from the polynomial residuals.
 R eta=ferr*(1+U*N)*2+U;
 data[0]=eta;
 if(!(eta<.1L)){free(metric);return -1;}
 R transport=expl(eta/(1-eta))-1+U; // replace tiny loss by expm1 below
 transport=expm1l(eta/(1-eta))*(1+U)+U;
 for(int r=0;r<4;r++)data[1+r]=perr[r]*(1+U*N*4)+proj[r]*(U*N*4);
 data[5]=transport;
 R cg=ferrG*(1+4*ferrG)+U;
 R maxmet=0;for(int j=0;j<G;j++)maxmet=MAX(maxmet,metric[j]);
 data[6]=maxmet;data[7]=metric[N];data[8]=metric[N-1];
 for(int b=0;b<12;b++){
  R *row=packed+(12+5*b)*M;
  R *meta=data+9+6*b;
  meta[0]=pberr[b]*(1+4*U*G)+pnorm[b]*4*U*G+(1+cg)*maxmet*source_l1_error[b];
  R q[M]={0},p[M]={0},r[M]={0};
  R residual=0,sumproj[5]={0},compactnorm[5]={0};
  for(int j=G-1;j>=0;j--){
   R m=nrm(q);
   for(int z=0;z<5;z++){R k=w[(size_t)z*N+j];bump(row+z*M,q,k);sumproj[z]+=fabsl(k)*m;compactnorm[z]+=fabsl(k)*metric[j];}
   if(j==0)break;
   R bj=src[(size_t)b*G+j],d=lam-c[j];
   step(r,q,p,-a[j+1],d,1/a[j],x,bj);
   R re=rr(a[j],d,a[j+1],x,nrm(r),m,nrm(p),fabsl(q[P]))+U*fabsl(bj);
   residual+=re*metric[j];
   memcpy(p,q,sizeof q);memcpy(q,r,sizeof q);
  }
  // Causal backward Green kernel |p_i s_j - s_i p_j|/1600.
  R err=((1+cg)*(1+cg)*residual*(1+4*U*G)
           +(1+cg)*(1+cg)*maxmet*source_l1_error[b])/1600;
  for(int z=0;z<5;z++)meta[1+z]=sumproj[z]*4*U*N+err*compactnorm[z];
 }
 free(metric);return 1;
}
void history(int N,const double *q,const double *p,const double *f,const char *aa,R *out){
 Q angle=strtoflt128(aa,0),zr=cosq(angle),zi=sinq(angle),cr=1,ci=0;
 Q acc[78]={0};
 for(int j=0;j<N;j++){
  Q u=j/(Q)N, pt[M]={1,0,0,0,0,0};
  for(int k=1;k<M;k++)pt[k]=pt[k-1]*u/k;
  for(int l=0;l<2;l++)for(int g=0;g<3;g++){
   Q a=q[6*(size_t)j+l*3+g],b=(Q)f[l]*p[6*(size_t)j+g],c=(Q)f[2+l]*p[6*(size_t)j+3+g];
   Q v=a-b-c,*d=acc+(l*3+g)*(2*M+1);
   d[2*M]+=fabsq(a)+fabsq(b)+fabsq(c);
   for(int k=0;k<M;k++){d[2*k]+=v*cr*pt[k];d[2*k+1]+=v*ci*pt[k];}
  }
  Q y=cr*zr-ci*zi;ci=cr*zi+ci*zr;cr=y;
 }
 for(int i=0;i<78;i++)out[i]=(R)acc[i];
}
int filter128(int N,const R*raw,R*out,R*err){
 int G=N+24;
 Q *p=malloc(sizeof(Q)*G),*d=malloc(sizeof(Q)*G),*a=calloc(G+1,sizeof(Q)),*v=calloc(G,sizeof(Q)),*s=calloc(G,sizeof(Q));
 if(!p||!d||!a||!v||!s)return 0;
 for(int j=0;j<G;j++){
  Q x=j,den=3*x*x+3*x+1,t=1/(3*(x+1)*(x+1));
  p[j]=sqrtq(den/192000)*(j%2?-1:1);
  d[j]=(3200+1600/den)/6400;
  a[j+1]=.25Q/sqrtq(1-t+t*t);
 }
 for(int b=0;b<12;b++){
  Q nrm=0;
  for(int j=0;j<G;j++){
   v[j]=j<N?(Q)raw[(size_t)b*N+j]*p[j]:0;
   nrm+=fabsq(v[j]);
  }
  for(int i=0;i<24;i++){
   for(int j=0;j<G;j++)
    s[j]=d[j]*v[j]+(j?a[j]*v[j-1]:0)+(j+1<G?a[j+1]*v[j+1]:0);
   Q *tmp=v;v=s;s=tmp;
  }
  Q mass=0;
  for(int j=0;j<G;j++){mass+=fabsq(v[j]);out[(size_t)b*G+j]=(R)v[j];}
  // L1 whole filter incl. source coordinate conversion and output rounding.
  err[b]=(R)(0x1p-92Q*nrm+0x1p-62Q*mass);
 }
 free(p);free(d);free(a);free(v);free(s);
 return 1;
}
