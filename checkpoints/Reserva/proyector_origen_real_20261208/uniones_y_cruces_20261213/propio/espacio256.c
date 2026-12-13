/* Camino rápido de precision.py: enteros GMP y sustitución exacta.
   Las soluciones candidatas pueden usar recíprocos truncados. */
#include <gmp.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
enum {P=256, BYTES=73};
static int J,ns[12];
static mpz_t *A,*D,*MU,*O[2],*src[12],*rhs,*inv,*col[3],*yr,*yi;
static mpz_t amt[12],r,aux,tmp,num,e0,alpha[4],dot[2][12];
static mpz_t *vec(int n){
  mpz_t *v=calloc(n,sizeof(mpz_t));assert(v);
  for(int i=0;i<n;i++)mpz_init(v[i]);return v;
}
static void get(mpz_t a,const unsigned char *p){
  mpz_import(a,BYTES-1,1,1,1,0,p+1);if(p[0])mpz_neg(a,a);
}
static void put(unsigned char *p,mpz_t a){
  size_t n=0;unsigned char t[2*BYTES];
  mpz_export(t,&n,1,1,1,0,a);
  assert(n<BYTES);memset(p,0,BYTES);p[0]=(mpz_sgn(a)<0);memcpy(p+BYTES-n,t,n);
}
static mpz_t *readvec(int n,const unsigned char **p){
  mpz_t *v=vec(n);
  for(int i=0;i<n;i++){get(v[i],*p);*p+=BYTES;}return v;
}
void inicia(int j,const int *ln,const unsigned char *p){
 J=j;
 A=readvec(J+2,&p);D=readvec(J+1,&p);MU=readvec(J+1,&p);
 for(int k=0;k<2;k++)O[k]=readvec(J+1,&p);
 rhs=vec(J+1);inv=vec(J+1);yr=vec(J+1);yi=vec(J+1);
 for(int k=0;k<3;k++)col[k]=vec(J+1);
 mpz_inits(r,aux,tmp,num,e0,NULL);
 for(int k=0;k<4;k++)mpz_init(alpha[k]);
 mpz_set_ui(num,1);mpz_mul_2exp(num,num,2*P);
 for(int j0=0;j0<J;j0++)mpz_fdiv_q(inv[j0],num,A[j0+1]);
 for(int j0=0;j0<12;j0++){
   assert(ln[j0]>0&&ln[j0]<=J+1);ns[j0]=ln[j0];src[j0]=readvec(ln[j0],&p);
   mpz_init(amt[j0]);mpz_init(dot[0][j0]);mpz_init(dot[1][j0]);
   for(int u=0;u<ln[j0];u++){mpz_abs(aux,src[j0][u]);mpz_add(amt[j0],amt[j0],aux);}
 }
}
void candidatos(const unsigned char *ep,unsigned char *out){
 get(e0,ep);
 for(int j=0;j<=J;j++){
  mpz_mul(tmp,MU[j],e0);mpz_fdiv_q_2exp(tmp,tmp,P);mpz_sub(rhs[j],D[j],tmp);
 }
 mpz_set_ui(col[0][0],1);mpz_mul_2exp(col[0][0],col[0][0],P);
 mpz_set_ui(col[1][0],0);mpz_set_ui(col[2][0],0);
 for(int k=0;k<3;k++){
  mpz_t *u=col[k];
  for(int j=0;j<J;j++){
    mpz_mul(tmp,rhs[j],u[j]);if(j)mpz_submul(tmp,A[j],u[j-1]);
    mpz_fdiv_q_2exp(tmp,tmp,P);if(k)mpz_sub(tmp,tmp,O[k-1][j]);
    mpz_mul(tmp,tmp,inv[j]);mpz_fdiv_q_2exp(u[j+1],tmp,P);
    assert(mpz_sizeinbase(u[j+1],2)<320);
  }
  put(out,u[J-1]);out+=BYTES;put(out,u[J]);out+=BYTES;
 }
}
static void residual(mpz_t *u,int k){
 for(int j=0;j<J;j++){
   mpz_mul(tmp,rhs[j],u[j]);
   if(j)mpz_submul(tmp,A[j],u[j-1]);
   mpz_submul(tmp,A[j+1],u[j+1]);
   if(k&&u==yr){mpz_mul_2exp(aux,O[k-1][j],P);mpz_sub(tmp,tmp,aux);}
   mpz_abs(tmp,tmp);mpz_add(r,r,tmp);
 }
}
void productos(const unsigned char *p,unsigned char *out){
 for(int j=0;j<4;j++){get(alpha[j],p);p+=BYTES;}
 for(int k=0;k<2;k++){
   for(int j=0;j<=J;j++){
     mpz_mul(tmp,alpha[2*k],col[0][j]);mpz_fdiv_q_2exp(tmp,tmp,P);mpz_add(yr[j],tmp,col[k+1][j]);
     mpz_mul(tmp,alpha[2*k+1],col[0][j]);mpz_fdiv_q_2exp(yi[j],tmp,P);
     assert(mpz_sizeinbase(yr[j],2)<290&&mpz_sizeinbase(yi[j],2)<290);
   }
   mpz_set_ui(r,0);residual(yr,k+1);residual(yi,0);put(out,r);out+=BYTES;
   for(int j=J-1;j<=J;j++){put(out,yr[j]);out+=BYTES;put(out,yi[j]);out+=BYTES;}
   for(int j=0;j<12;j++){
      mpz_set_ui(dot[0][j],0);mpz_set_ui(dot[1][j],0);
      for(int x=0;x<ns[j];x++){mpz_addmul(dot[0][j],yr[x],src[j][x]);mpz_addmul(dot[1][j],yi[x],src[j][x]);}
      put(out,dot[0][j]);out+=BYTES;put(out,dot[1][j]);out+=BYTES;put(out,amt[j]);out+=BYTES;
   }
 }
}
