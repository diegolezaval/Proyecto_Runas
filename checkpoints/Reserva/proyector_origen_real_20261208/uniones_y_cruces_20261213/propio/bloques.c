/* Schur por bloques cortos, con refinamiento en la ecuación transpuesta.
   Se conservan los residuos y productos de la referencia en binary128. */
#define multiply multiply_ref
#include "abierto.c"
#undef multiply
typedef long double L;
typedef long double complex V;
enum {BLOCK=48};
static L invp[CAP+1],bl[CAP+1],cr[CAP+1],diagb[CAP+1],alink[CAP+1];
static int cells[CAP/BLOCK+4],nb;
static V right[CAP+1], rrh[CAP/BLOCK+4], ans[CAP/BLOCK+4];
static Z pass[CAP+1];
static int factor(L e) {
 int J=last;
 nb=0;
 for(int j=0;j<J;j+=BLOCK) cells[nb++]=j;
 cells[nb++]=J;
 for(int j=0;j<=J;j++)diagb[j]=(L)(diag[j]-(Q)e*mu[j]);
 for(int k=0;k<nb-1;k++){
  int a0=cells[k], b0=cells[k+1];
  L fill=-(L)sub[a0+1];
  for(int j=a0+1;j<b0;j++){
   L q=diagb[j],c=-(L)sub[j+1];
   if(!isfinite(q)||fabsl(q)<1e-14L)return 0;
   invp[j]=1/q;bl[j]=fill*invp[j];cr[j]=c*invp[j];
   diagb[a0]-=fill*bl[j];diagb[j+1]-=c*cr[j];fill=-c*bl[j];
  }
  alink[k]=fill;
 }
 for(int k=0;k<nb-1;k++){
  int a0=cells[k],b0=cells[k+1];
  if(!isfinite(diagb[a0])||fabsl(diagb[a0])<1e-14L)return 0;
  invp[a0]=1/diagb[a0];
  cr[a0]=alink[k]*invp[a0];
  diagb[b0]-=alink[k]*cr[a0];
 }
 return 1;
}
static void step(Z *q,Z r){
 int J=last;
 for(int j=0;j<=J;j++)right[j]=(L)__real__ q[j]+I*(L)__imag__ q[j];
 for(int k=0;k<nb-1;k++){
  int a0=cells[k],b0=cells[k+1];
  for(int j=a0+1;j<b0;j++){
    right[a0]-=bl[j]*right[j];right[j+1]-=cr[j]*right[j];
  }
 }
 rrh[0]=right[0];
 for(int k=1;k<nb;k++)
   rrh[k]=right[cells[k]]-cr[cells[k-1]]*rrh[k-1];
 ans[nb-1]=rrh[nb-1]/(diagb[J]-(L)sub[J+1]*((L)__real__ r+I*(L)__imag__ r));
 q[J]=make(creall(ans[nb-1]),cimagl(ans[nb-1]));
 for(int k=nb-2;k>=0;k--){
   int a0=cells[k],b0=cells[k+1];
   V res=ans[k]=rrh[k]*invp[a0]-cr[a0]*ans[k+1];
   q[a0]=make(creall(res),cimagl(res));
   V next=ans[k+1];
   for(int j=b0-1;j>a0;j--){
      next=invp[j]*right[j]-bl[j]*res-cr[j]*next;
      q[j]=make(creall(next),cimagl(next));
   }
 }
}
void multiply(const char *args,char *buf){
 Q val[7];
 for(int i=0;i<7;i++)val[i]=strtoflt128(args+64*i,NULL);
 int J=last;
 Q e=val[0];
 Z r=make(val[1],val[2]), add[2]={make(val[3],val[4]),make(val[5],val[6])};
 if(!factor((L)e)){multiply_ref(args,buf);return;}
 for(int i=0;i<2;i++){
  for(int j=0;j<=J;j++)pass[j]=obs[j][i]+(j==J?add[i]:0);
  step(pass,r);
  for(int j=0;j<=J;j++)y[j][i]=pass[j];
  for(int attempt=0;attempt<2;attempt++){
    for(int j=0;j<=J;j++){
      Z g=y[j][i],left=j?sub[j]*y[j-1][i]:0,right=j==J?sub[j+1]*r*g:sub[j+1]*y[j+1][i];
      pass[j]=obs[j][i]+(j==J?add[i]:0)-((diag[j]-e*mu[j])*g-left-right);
    }
    step(pass,r);
    for(int j=0;j<=J;j++)y[j][i]+=pass[j];
  }
 }
 for(int i=0;i<2;i++){
   Q er=0,A=0,B=0,su[12]={0},magb[12]={0}; Z sums[12]={0};
   for(int j=0;j<=J;j++){
     Z g=y[j][i],left=j?sub[j]*y[j-1][i]:0,right=j==J?sub[j+1]*r*g:sub[j+1]*y[j+1][i];
     Z v=(diag[j]-e*mu[j])*g-left-right-obs[j][i]-(j==J?add[i]:0);
     er+=mag(v);A+=mag(g);B+=fabsq(obs[j][i]);
     if(j<63000)for(int f=0;f<12;f++){
        Q b=rhs[j][f];
        sums[f]+=g*b;su[f]+=fabsq(b);magb[f]+=mag(g)*fabsq(b);
     }
   }
   put(&buf,er);put(&buf,A);put(&buf,B);put(&buf,mag(y[J][i]));
   for(int f=0;f<12;f++){emit(&buf,sums[f]);put(&buf,su[f]);put(&buf,magb[f]);}
 }
}
/* Momentos j/n de la historia para un centro. Todo el anclaje de fase se
   devuelve al evaluar la serie; no se usa interpolación de las retomas. */
void history_mom(int m,int M,uint64_t lo,uint64_t hi,char *buf){
 U c=((U)hi<<64)+lo;assert(hi<(1ULL<<57));assert(M>=0&&M<=48);
 int min=m==1?0:2,max=m==1?2:3;
 for(int t=0;t<2;t++){
   F b[49][6]={{0}},d[49][6]={{0}};
   U unit=((U)1<<126)/len[t];
   for(int j=len[t]-1;j>=0;j--){
     U x=unit*j;
     for(int i=0;i<2;i++)for(int k=min;k<max;k++){
       int z0=3*i+k; F v=ys[t][6*j+z0];
       for(int l=0;l<=M;l++){
         F tmp=b[l][z0]+(b[l][z0]-d[l][z0])+v-prod(b[l][z0],c);
         d[l][z0]=b[l][z0];b[l][z0]=tmp;
         v=prod(v,x);
       }
     }
   }
   for(int l=0;l<=M;l++)for(int i=0;i<6;i++)for(int k=0;k<2;k++){
     F q=k?d[l][i]:b[l][i];put(&buf,(Q)(int64_t)(q>>64));put(&buf,(Q)(uint64_t)q);
   }
 }
}
