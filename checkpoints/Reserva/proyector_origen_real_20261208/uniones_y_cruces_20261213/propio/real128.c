/* Resolvente transpuesto: una regular y dos particulares reales.
   Se impone la salida compleja sólo en la última fila. */
#define multiply multiply_ref
#include "abierto.c"
#undef multiply
static Q col[3][CAP+1],ra[CAP+1],pinv[CAP+1];
static int oldJ=-1;
void multiply(const char *args,char *buf){
 Q val[7];
 for(int i=0;i<7;i++)val[i]=strtoflt128(args+64*i,NULL);
 int J=last;
 Q e=val[0];
 Z r=make(val[1],val[2]),add[2]={make(val[3],val[4]),make(val[5],val[6])};
 if(oldJ!=J){for(int j=0;j<=J;j++)pinv[j]=1/sub[j+1];oldJ=J;}
 col[0][0]=1;col[1][0]=col[2][0]=0;
 for(int j=0;j<=J;j++)ra[j]=diag[j]-e*mu[j];
 for(int k=0;k<3;k++){
  Q prev=0,t=col[k][0];
  for(int j=0;j<J;j++){
   Q v=(ra[j]*t-sub[j]*prev-(k?obs[j][k-1]:0))*pinv[j];
   col[k][j+1]=v;prev=t;t=v;
  }
 }
 Z d=ra[J]-sub[J+1]*r, W=d*col[0][J]-sub[J]*col[0][J-1];
 if(mag(W)<1e-18Q){multiply_ref(args,buf);return;}
 for(int i=0;i<2;i++){
   Q *f=col[i+1];
   Z alpha=(obs[J][i]+add[i]-d*f[J]+sub[J]*f[J-1])/W;
   for(int j=0;j<=J;j++)y[j][i]=f[j]+alpha*col[0][j];
 }
 for(int i=0;i<2;i++){
   Q er=0,A=0,B=0,su[12]={0},magb[12]={0};
   Z sums[12]={0};
   for(int j=0;j<=J;j++){
     Z g=y[j][i],left=j?sub[j]*y[j-1][i]:0,right=j==J?sub[j+1]*r*g:sub[j+1]*y[j+1][i];
     Z v=(diag[j]-e*mu[j])*g-left-right-obs[j][i]-(j==J?add[i]:0);
     er+=mag(v);A+=mag(g);B+=fabsq(obs[j][i]);
     if(j<63000)for(int f=0;f<12;f++){
        Q b=rhs[j][f];
        sums[f]+=g*b;
        su[f]+=fabsq(b);
        magb[f]+=mag(g)*fabsq(b);
     }
   }
   put(&buf,er);put(&buf,A);put(&buf,B);put(&buf,mag(y[J][i]));
   for(int f=0;f<12;f++){
     emit(&buf,sums[f]);put(&buf,su[f]);put(&buf,magb[f]);
   }
 }
}
