/* Transformada de Cauchy para dos reglas sin nodos comunes.
   Para cada centro se guardan momentos de orden 0..r-1 del grupo fuente.
   Solo se usa la expansión si radio/distancia <= eta. */
#include <math.h>
#include <assert.h>
#include <stdlib.h>
#include <stdint.h>
#define NC 16
#define LEAF 80
typedef struct{
    int l,r,left,right;
    double c,h;
    double *agg;
} Block;
typedef struct{
    int rank,used;double eta;
    Block *z; const double *points,*src;
} Tree;
static int build(Tree*T,int lo,int hi){
    int idx=T->used++,n=T->rank;
    Block *a=T->z+idx;
    a->l=lo;a->r=hi;
    double u=T->points[lo],v=T->points[hi-1];
    a->c=u+.5*(v-u);a->h=fmax(fabs(u-a->c),fabs(v-a->c));
    a->left=a->right=-1;
    a->agg=NULL;
    if(hi-lo<=LEAF)return idx;
    assert(a->h>0);
    a->agg=calloc(n*NC,sizeof(double));assert(a->agg);
    for(int j=lo;j<hi;j++){
        double p=(T->points[j]-a->c)/a->h,x=1;
        for(int k=0;k<n;k++,x*=p){
            for(int m=0;m<NC;m++)a->agg[k*NC+m]+=x*T->src[j*NC+m];
        }
    }
    int mid=(lo+hi)/2;
    a->left=build(T,lo,mid);a->right=build(T,mid,hi);
    return idx;
}
static void integrate(const Tree *T,int idx,double x,double *restrict ans) {
    const Block *a=T->z+idx;
    double d=x-a->c;
    if(a->left==-1){
        for(int j=a->l;j<a->r;j++){
            double y=T->points[j];assert(x!=y);
            double w=.5*(1+x*y)/(x-y);
            for(int u=0;u<NC;u++)ans[u]+=w*T->src[j*NC+u];
        }
    }else if(a->h<=T->eta*fabs(d)){
        const double *p=a->agg;
        double w=.5*(1+x*x)/d,t=a->h/d;
        for(int u=0;u<NC;u++)ans[u]+=(w-.5*x)*p[u];
        for(int k=1;k<T->rank;k++){
            w*=t;
            for(int u=0;u<NC;u++)ans[u]+=w*p[k*NC+u];
        }
    }else{
        integrate(T,a->left,x,ans);integrate(T,a->right,x,ans);
    }
}
void apply(int ns,int nt,int n,double eta,const double*x,const double*y,const double*mat,double*out){
    assert(ns>0&&n>=12&&eta<=.45);
    for(int j=1;j<ns;j++)assert(y[j]>=y[j-1]);
    Tree T={n,0,eta,calloc(4*ns/LEAF+8,sizeof(Block)),y,mat};
    build(&T,0,ns);
    for(int i=0;i<nt;i++)integrate(&T,0,x[i],out+i*NC);
    for(int k=0;k<T.used;k++)free(T.z[k].agg);
    free(T.z);
}
