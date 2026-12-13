/* Un único proceso. Incluye exclusivamente el lector y preparación fijados. */
#include "abierto.c"
#include <limits.h>
enum {P=100, W=2048, NT=28, NB=481, ORD=200};
typedef struct{F r,i;} dual;
static F aa[CAP+2],dd[CAP+1],mm[CAP+1],ia[CAP+1],oo[2][CAP+1],src[CAP+1][12];
static dual mom[2][NB][6][NT+1];
static Q mass0[12],lastrow[2][6];
static Q chart[128][2],t0[2],freq[2];
static int degree[128],Ntab;
static Z polys[128][3][ORD+1];
static Q radius[128][3];
static Q pdata[15],prad[15];
static Q on=0x1p100Q;
static inline F fix(Q v){assert(fabsq(v)<0x1p20Q);return (F)(v*on);}
static inline Q realf(F x){return (Q)x/on;}
static inline F absf(F x){return x<0?-x:x;}
/* Producto exacto redondeado a -infinito. Se compila con -fwrapv. */
static inline F mul(F x,F y){
 int64_t a=x>>64,c=y>>64;uint64_t b=x,d=y;
 F mid=(F)a*d+(F)c*b+(((U)b*d)>>64);
 return (F)a*c*((F)1<<28)+(mid>>36);
}
static inline Z expi(Q a){Q si,co;sincosq(a,&si,&co);return make(co,si);}
static inline Q readq(const char **s){Q x=strtoflt128(*s,NULL);*s+=64;return x;}
void table(int d,const char *s){
 int k=Ntab++;assert(k<128&&d<=ORD);degree[k]=d;
 chart[k][0]=readq(&s);chart[k][1]=readq(&s);
 for(int j=0;j<3;j++){
    radius[k][j]=readq(&s);
    for(int l=0;l<=d;l++){Q r=readq(&s),im=readq(&s);polys[k][j][l]=make(r,im);}
 }
}
void start(const char *data,const char *arcs){
 Ntab=0;
 for(int j=0;j<15;j++){pdata[j]=readq(&data);prad[j]=readq(&data);}
 for(int r=0;r<2;r++)for(int j=0;j<6;j++)lastrow[r][j]=readq(&data);
 assert(last==64000);
 for(int j=0;j<=last+1;j++){
   aa[j]=fix(sub[j]);ia[j]=j?fix(1/sub[j]):0;
   if(j>last)break;
   dd[j]=fix(diag[j]);mm[j]=fix(mu[j]);
   for(int k=0;k<2;k++)oo[k][j]=fix(obs[j][k]);
   for(int k=0;k<12;k++){
      src[j][k]=fix(rhs[j][k]);mass0[k]+=fabsq(rhs[j][k]);
   }
 }
 for(int k=0;k<12;k++)assert(mass0[k]<1);
 t0[0]=readq(&arcs);t0[1]=readq(&arcs);
}
void prepare(){
 for(int m=0;m<2;m++){
    int a=m?2:0,b=m?3:2;
    dual *coef=malloc((NT+1)*W*sizeof(dual));assert(coef);
    for(int j=0;j<W;j++){
       Q x=(Q)(j-W/2)/(W/2);
       Z z=expi(t0[m]*(j-W/2));
       for(int l=0;l<=NT;l++){
          coef[j*(NT+1)+l]=(dual){fix(__real__ z),fix(__imag__ z)};
          z*=x;
       }
    }
    for(int t=0;t<2;t++)for(int n=0;n<len[t];n++)for(int f=0;f<2;f++)for(int k=a;k<b;k++){
       int id=f*3+k;
       F q=ys[t][6*n+id]>>(S-P);
       dual *s=mom[t][n/W][id],*z=coef+(n%W)*(NT+1);
       for(int l=0;l<=NT;l++){
          s[l].r+=mul(q,z[l].r);s[l].i+=mul(q,z[l].i);
       }
    }
    free(coef);
 }
}
static void pref(int m,Q th,Z h0[2][6]){
 Q delta=(th-t0[m])*(W/2);assert(fabsq(delta)<1);
 F weights[NT+1];Q c=1;
 for(int i=0;i<=NT;i++){weights[i]=fix(c);c*=delta/(i+1);}
 Z step=expi(W*th);
 for(int t=0;t<2;t++){
   int a=m?2:0,b=m?3:2;
   Z phase=expi((W/2-384000*t)*th);
   F x[6]={0},y[6]={0};
   for(int j=0;j*W<len[t];j++){
     assert(j<NB);
     F re=fix(__real__ phase),im=fix(__imag__ phase);
     for(int f=0;f<2;f++)for(int k=a;k<b;k++){
       int id=3*f+k;dual *row=mom[t][j][id];
       F A=0,B=0;
       for(int l=0;l<=NT;l++){
          F r=mul(weights[l],row[l].r),q=mul(weights[l],row[l].i);
          switch(l%4){case 0:A+=r;B+=q;break;case 1:A-=q;B+=r;break;
             case 2:A-=r;B-=q;break;default:A+=q;B-=r;}
       }
       x[id]+=mul(A,re)-mul(B,im);y[id]+=mul(A,im)+mul(B,re);
     }
     phase*=step;
   }
   for(int f=0;f<2;f++)for(int k=a;k<b;k++)h0[t][3*f+k]=make(realf(x[3*f+k]),realf(y[3*f+k]));
 }
}
static Z series(int id,int h,Q t){
    assert(fabsq(t)<1.00000000000000001Q);
    Z x=0,y=0;
    for(int l=degree[id];l>=1;l--){Z z=polys[id][h][l]+2*t*x-y;y=x;x=z;}
    return polys[id][h][0]+t*x-y;
}
static void spatial(int id,Q p,Q e,Q sn,Z ret[2][12],Q er[2][12],Q info[3]){
 Q t=(p-chart[id][0])/chart[id][1];
 Z r=series(id,0,t),h[2]={series(id,1,t),series(id,2,t)};
 F u[3]={((F)1)<<P,0,0},v[3]={0},s[3]={0},sum[3][12]={{0}},ef=fix(e);
 const F MAX=((F)1)<<(P+18);
 for(int j=0;j<=last;j++){
    for(int l=0;l<3;l++){
        assert(absf(u[l])<MAX);s[l]+=absf(u[l]);assert(s[l]<((F)1<<126));
        if(j<63000)for(int k=0;k<12;k++)sum[l][k]+=mul(src[j][k],u[l]);
    }
    if(j==last)break;
    F g=dd[j]-mul(ef,mm[j]);
    for(int k=0;k<3;k++){
       F a=mul(g,u[k])-mul(aa[j],v[k])-(k?oo[k-1][j]:0);
       v[k]=u[k];u[k]=mul(a,ia[j+1]);
    }
 }
 Q Su=realf(s[0]);
 Z end=diag[last]-e*mu[last]-sub[last+1]*r;
 Z Wr=end*realf(u[0])-sub[last]*realf(v[0]);assert(cabsq(Wr)>1e-7Q);
 info[0]=0;info[1]=0;info[2]=0;
 for(int k=0;k<2;k++){
    int l=k+1;
    Z a=(obs[last][k]+h[k]-end*realf(u[l])+sub[last]*realf(v[l]))/Wr;
    Q z=mag(a),Ss=realf(s[l]);
    assert(z<10);
    Z yJ=realf(u[l])+a*realf(u[0]);Z yP=realf(v[l])+a*realf(v[0]);
    Q residual=mag(end*yJ-sub[last]*yP-obs[last][k]-h[k]);
    residual+=((1+z)*30*(last+1)+100*(Ss+z*Su))/on+1e-27Q*(1+z*Su+Ss)/(last+1);
    residual+=2.1Q*((radius[id][0]+1e-26Q)*mag(yJ)+radius[id][k+1]+1e-26Q)+1e-25Q;
    if(residual>info[0])info[0]=residual;
    for(int j=0;j<12;j++){
       ret[k][j]=realf(sum[l][j])+a*realf(sum[0][j]);
       er[k][j]=37*residual*(mass0[j]+1e-20Q)/sn+((last+1)*(1+z)+5*(Ss+z*Su))/on+1e-25Q;
       if(er[k][j]>info[1])info[1]=er[k][j];
       if(mag(ret[k][j])>info[2])info[2]=mag(ret[k][j]);
       assert(mag(ret[k][j])<1);
    }
 }
}

static inline Z sh(Z a,int s){return s==1?a:conjq(a);}
static inline Z combine(Z *a,int m,int s){return m?sh(a[2],s):sh(a[0],s)+make(0,1)*sh(a[1],s);}
static inline Q errc(Q *a,int m){return m?a[2]:a[0]+a[1];}
static inline Z valq(Q *a,int m){return m?a[2]:make(a[0],a[1]);}
static Z K(int right,Z z,Q e){
 int start=right?239:0,d=right?-1:1,n=right?80:160;
 Q y=2240.5Q+start;
 Z old=z*(y/(y-d)),v=1;
 for(int k=0;k<n;k++){
   Q x=y+k*d,A=(x-d*.5Q)*(x-d*.5Q),B=(x+d*.5Q)*(x+d*.5Q);
   Z t=((A+B-e*(x*x+1.Q/12))*v-A*old)/B;
   old=v;v=t;
 }
 assert(cabsq(v)>.90Q); return old/v;
}
/* six quantities at each site are returned as real, imaginary, error.
   R,L, R0,L0 where the last pair is a diagnostic without the shared term. */
static void output(double **out,Z z,Q r){
    double a=(double)(__real__ z),b=(double)(__imag__ z);
    Q conv=mag(z-make(a,b));
    *(*out)++=a;*(*out)++=b;*(*out)++=(double)(1.000001Q*(r+conv+1e-25Q));
}
void site(int id,const char *arg,double *out){
 Q p=readq(&arg),s=sinq(p),e=4*sinq(p/2)*sinq(p/2);
 assert(p>.0099Q&&p<.051Q);
 Z z=expi(p),K1=K(0,z,e),K2=K(1,z,e),D=1-K1*K2;
 Q abD=cabsq(D);
 assert(abD>1.90Q*s&&cabsq(K1)<1.001Q&&cabsq(K2)<1.001Q);
 Z Y[2][12];Q er[2][12],info[3];
 spatial(id,p,e,s,Y,er,info);
 for(int j=0;j<3;j++)*out++=(double)(1.000001Q*info[j]);
 for(int m=0;m<2;m++){
    Q th=2*asinq(.0005Q*sqrtq((m?10000:1)+1600*e)),w=1000*sinq(th);
    Z H[2][6]={{0}},time=expi(600000*th);
    pref(m,th,H);
    for(int l=0;l<2;l++){
       int sig=l?1:-1;
       Z phase=sh(time,sig),mult=make(0,-sig*w);
       for(int t=0;t<2;t++){
           Q *m0=pdata+3+6*t,*dm=prad+3+6*t;
           Z q=valq(m0,m),v=valq(m0+3,m);
           Q qe=errc(dm,m),ve=errc(dm+3,m);
           Q den=6400+pdata[2]-1600*e;
           assert(den>6300);
           Z mode=q/2+1000*(v+mult*q)/den;
           Q de=qe/2+1000*((ve+w*qe)/6300+mag(v+mult*q)*prad[2]/(6300.Q*6300));
           Z row[2];Q err[2],es[2];
           for(int b=0;b<2;b++){
               row[b]=combine(H[t]+3*b,m,sig)+phase*valq(lastrow[t]+3*b,m)/2;
               err[b]=2e-22Q+1000*(errc(er[b]+6*t+3,m)+w*errc(er[b]+6*t,m));
               es[b]=err[b]+(fabsq(pdata[b])+prad[b])*de+prad[b]*mag(mode);
           }
           Z A[2][2]={{0}};
           Q pi=acosq(-1.Q);
           for(int k=-1;k<=1;k+=2){
             Z V[2];
             for(int b=0;b<2;b++)
                V[b]=row[b]+phase*1000*(combine(Y[b]+6*t+3,m,k)+mult*combine(Y[b]+6*t,m,k));
             Z scale=make(0,-sig*k/(2*pi))/sh(D,k);
             Z term=(V[1]-sh(K2,k)*V[0])*scale;
             Z sub0=phase*mode*(pdata[1]-sh(K2,k)*pdata[0])*scale;
             A[0][0]+=term-sub0;A[0][1]+=sh(K1,k)*(term-sub0);
             A[1][0]+=term;A[1][1]+=sh(K1,k)*term;
           }
           for(int r0=0;r0<2;r0++){
              Q *r=r0?err:es;
              Q u=(r[1]+1.001Q*r[0])/(pi*abD)+2e-20Q;
              output(&out,A[r0][0],u);
              output(&out,A[r0][1],1.002Q*u);
           }
       }
    }
 }
}

