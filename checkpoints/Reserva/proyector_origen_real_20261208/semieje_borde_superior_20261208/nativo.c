/* A single-worker symmetric FV recurrence for the compact right hand sides.
   Binary128. Scalar trace moments are returned as decimal strings; Python
   applies the homogeneous-basis residual margin and the Jost disk. */
#include <quadmath.h>
#include <math.h>
#include <stdlib.h>
#include <stdio.h>
typedef __float128 Q;
#define NR 12
#define NS 512
static Q jj(Q x){return 3*x*x+3*x+1;}
static Q sq(Q x){return x*x;}
static Q ipow(Q x,int n){
  Q y=1;
  while(n){if(n&1)y*=x;x*=x;n>>=1;}
  return y;
}
static Q small_sin(Q x){
  Q y=x,t=x,z=-x*x;
  for(int j=1;j<=10;j++){t*=z/((2*j)*(2*j+1));y+=t;}
  return y;
}
static Q maj(Q x,Q y){return fmaxq(x,y);}
static void put(char *out,int i,Q x){quadmath_snprintf(out+64*(size_t)i,64,"%.43Qe",x);}
int recurrence(int N,int B,const char*K,const double*rhs,const double*vec,
               const double*wg,const double*par,char*out){
  const Q k=strtoflt128(K,0);
  const Q shift=-6400*sq(small_sin(k/2));
  const Q lam=6400+shift;
  Q pp=0,ss=0,p=1,s=0,ac=0,sumin[NR]={0},sumps[NR]={0},sum0[NR]={0};
  Q ws_tail[2]={0},wp[2]={0},wh[2][NR]={{0}},wq[2][NR]={{0}};
  Q pface[2]={0}, Hface[2][NR]={{0}}, Cface[2][NR]={{0}};
  Q normb[NR]={0}, nparent[NR]={0}, aTrace[2][NR]={{0}}, aWeight[2][NR]={{0}}, normpr[2]={0}, normqs[2][NR]={{0}}, normpf[2]={0};
  Q maxbasis=0,mind=1,maxdet=0;
  Q rm[2],lp[2],rp[2],rho[2],cl[2],cr[2],norm[2];
  // Analytic preconditioning of the same resolvent:
  // (A-lambda)^(-1)b=(A-lambda)^(-1)(A/lambda)^24 b
  //                  -sum_(j=0)^23 (A/lambda)^j b/lambda.
  const int G=B+24;
  Q *cur=calloc(G*NR,sizeof(Q)),*next=calloc(G*NR,sizeof(Q)),*analy=calloc(G*NR,sizeof(Q)),*off=calloc(G+1,sizeof(Q)),*diagN=calloc(G,sizeof(Q));
  if(!cur||!next||!analy||!off||!diagN)return -1;
  for(int j=0;j<G;j++){
   Q i=j; diagN[j]=(3200+1600/jj(i))/lam;
   off[j+1]=1600/sqrtq(1-1/(3*sq(i+1)))/lam;
   if(j<B){
    Q rt=sqrtq(jj(i)/192000); int alt=j%2?-1:1;
    for(int z=0;z<NR;z++){
      Q b=alt*rt*rhs[(size_t)z*B+j]; cur[(size_t)z*G+j]=b;nparent[z]+=fabsq(b);
    }
   }
  }
  for(int k=0;k<24;k++){
    for(int z=0;z<NR;z++)for(int j=0;j<=B+k;j++){
     size_t u=(size_t)z*G+j;
     analy[u]-=cur[u]/lam;
     next[u]=diagN[j]*cur[u]+(j?off[j]*cur[u-1]:0)+(j+1<G?off[j+1]*cur[u+1]:0);
    }
    Q *tmp=cur;cur=next;next=tmp;
  }
  for(int u=0;u<2;u++){
   rho[u]=par[4*u];cl[u]=(Q)par[4*u+1]*vec[u*240]/(2240+.5Q);
   cr[u]=(Q)par[4*u+2]*vec[u*240+239]/(2480-.5Q);norm[u]=par[4*u+3];
   rm[u]=-cl[u]*ipow(rho[u],2241);lp[u]=cl[u]*ipow(rho[u],2240);rp[u]=cr[u]*rho[u];
  }
  for(int j=0;j<N;j++){
   int alt=(j%2)?-1:1;
   Q i=j,D=jj(i), root=sqrtq(D/192000);
   Q diag=3200+1600/D;
   Q an=1600/sqrtq(1-1/(3*sq(i+1)));
   if(j<G){
    for(int z=0;z<NR;z++){
     Q b=cur[(size_t)z*G+j];
     sumin[z]+=p*b;sum0[z]+=s*b;normb[z]+=fabsq(b);
    }
   }
   maxbasis=maj(maxbasis,maj(fabsq(p),fabsq(s)));
   if(j){
    Q det=fabsq(p*ss-s*pp);
    mind=fminq(mind,det);maxdet=maj(maxdet,det);
   }
   Q pnext=((lam-diag)*p-ac*pp)/an;
   Q snext=((lam-diag)*s-ac*ss)/an;
   if(!j)snext+=1/an;
   pp=p;p=pnext;ss=s;s=snext;ac=an;
  }
  // Recompute the same basis on the integration interval, now applying prefix
  // and suffix variation of constants to every compact source.
  Q ppJ=pp,ssJ=ss,pJ=p,sJ=s,acJ=ac;
  mind=fminq(mind,fabsq(p*ss-s*pp));maxbasis=maj(maxbasis,maj(fabsq(p),fabsq(s)));
  pp=ss=0;p=1;s=0;ac=0;
  for(int j=0;j<N;j++){
   int alt=(j%2)?-1:1;
   Q i=j,D=jj(i),root=sqrtq(D/192000);
   Q froot=alt/root,diag=3200+1600/D;
   Q an=1600/sqrtq(1-1/(3*sq(i+1)));
   Q W[2];
   for(int m=0;m<2;m++){
    Q al=rm[m]*(i+.5Q),ab=fabsq(al);
    if(j<2240){Q z=lp[m]*(i+.5Q);al+=z;ab+=fabsq(z);}
    else if(j<2480){Q z=(Q)wg[m*240+j-2240]*vec[m*240+j-2240];al+=z;ab+=fabsq(z);}
    else {Q z=rp[m]*(i+.5Q);al+=z;ab+=fabsq(z);rp[m]*=rho[m];}
    if(j<2240)lp[m]/=rho[m];
    rm[m]*=rho[m];
    W[m]=al*froot/norm[m];
    wp[m]+=W[m]*p;
    normpr[m]+=ab*fabsq(froot)/norm[m];
    if(j>=G)ws_tail[m]+=W[m]*s;
   }
   int fa=j==2399?0:(j==2400?1:-1);
   if(fa>=0){
    pface[fa]=froot*p;
    normpf[fa]=fabsq(froot);
   }
   if(j<G)for(int z=0;z<NR;z++){
    Q x=0;
    if(j<B)x=rhs[(size_t)z*B+j]; Q b=cur[(size_t)z*G+j];sumps[z]+=p*b;sum0[z]-=s*b;
    Q an=analy[(size_t)z*G+j];
    Q anH=s*sumps[z]+p*sum0[z];
    if(fa>=0){Hface[fa][z]=froot*anH;Cface[fa][z]=x;aTrace[fa][z]=an*froot;}
    for(int m=0;m<2;m++){
     wh[m][z]+=W[m]*anH;aWeight[m][z]+=W[m]*an;
     wq[m][z]+=W[m]*alt*root*x;
     normqs[m][z]+=fabsq(W[m]*alt*root*x);
    }
   }
   Q pnext=((lam-diag)*p-ac*pp)/an;
   Q snext=((lam-diag)*s-ac*ss)/an;
   if(!j)snext+=1/an;
   pp=p;p=pnext;ss=s;s=snext;ac=an;
  }
  int o=0;const Q info[]={ppJ,ssJ,pJ,sJ,acJ,maxbasis,mind,maxdet,wp[0],wp[1],
    normpr[0],normpr[1],pface[0],pface[1],normpf[0],normpf[1]};
  for(int i=0;i<16;i++)put(out,o++,info[i]);
  for(int z=0;z<NR;z++){
   for(int m=0;m<2;m++)wh[m][z]+=ws_tail[m]*sumin[z];
   const Q ff[]={sumin[z],normb[z],Hface[0][z],Hface[1][z],wh[0][z],wh[1][z],
                 Cface[0][z],Cface[1][z],wq[0][z],wq[1][z],normqs[0][z],normqs[1][z],
                 aTrace[0][z],aTrace[1][z],aWeight[0][z],aWeight[1][z],nparent[z]};
   for(int i=0;i<17;i++)put(out,o++,ff[i]);
  }
  free(cur);free(next);free(analy);free(off);free(diagN);
  return o;
}
/* Causal prefix after subtraction of the recorded pre-formed weights.
   rotation and projected samples in quad. For each field/face: Re, Im,
   then absolute l1 of the contributing products for error certification. */
int prefix(int N,const double*q,const double*x,const double*vv,const char*re,const char*im,char*o){
 Q cr=strtoflt128(re,0),ci=strtoflt128(im,0),a=1,b=0;
 Q sr[6]={0},si[6]={0},norm[6]={0},dr[6]={0},di[6]={0},normd[6]={0};
 for(int n=0;n<N;n++){
  for(int l=0;l<2;l++)for(int g=0;g<3;g++){
   int j=l*3+g;
   Q p=(Q)q[6*(size_t)n+j],v=(Q)vv[l]*x[6*(size_t)n+g],w=(Q)vv[2+l]*x[6*(size_t)n+3+g];
   Q z=p-v-w;
   sr[j]+=z*a;si[j]+=z*b;
   dr[j]+=-n*z*b;di[j]+=n*z*a;
   Q nc=fabsq(p)+fabsq(v)+fabsq(w);norm[j]+=nc;normd[j]+=n*nc;
  }
  Q y=a*cr-b*ci;b=a*ci+b*cr;a=y;
 }
 for(int j=0;j<6;j++){
  put(o,6*j,sr[j]);put(o,6*j+1,si[j]);put(o,6*j+2,norm[j]);
  put(o,6*j+3,dr[j]);put(o,6*j+4,di[j]);put(o,6*j+5,normd[j]);
 }
 return 36;
}
