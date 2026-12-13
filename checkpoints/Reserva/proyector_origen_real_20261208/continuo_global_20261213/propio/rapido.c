/* Soluciones reales para un bloque de p. Una hebra, sin asignación dinámica por sitio.
   L,D en la frontera pasan por el cociente saliente complejo antes de proyectar. */
#include <math.h>
#include <stdlib.h>
#include <complex.h>
#include <stdint.h>
#include <assert.h>
#define NJ 82002
#define BLK 32
typedef long double LD;
typedef long double complex Cq;
static double A[NJ],B[NJ],Q[NJ],O[2][NJ],F[NJ][12];
static LD aa[NJ],bb[NJ],dd[NJ],oo[2][NJ],ff[NJ][12];
static int J;
void setup(int last,const LD *obs,const LD *rhs) {
    J=last;assert(J<=82000);
    for(int j=0;j<=J+1;j++){
        LD x=j+.5L,a=1+1.L/(4.L*j*j-1),b=2+.5L/(x*x),m=1+1.L/(12*x*x);
        aa[j]=a;bb[j]=b;dd[j]=m;
        LD inv=1-1.L/(4.L*(j+1)*(j+1));
        A[j]=a*inv; B[j]=b*inv; Q[j]=m*inv;
        if(j>J)break;
        for(int k=0;k<2;k++){
            oo[k][j]=obs[2*j+k];O[k][j]=oo[k][j]*inv;
        }
        for(int k=0;k<12;k++)F[j][k]=ff[j][k]=rhs[12*j+k];
    }
}
/* Una regular y dos particulares. Solo los 12 productos de cada columna requieren reducción. */
static void block(int channel,const double*restrict en,double *restrict res){
    double prev[BLK]={0},now[BLK]={0},tot[12][BLK]={{0}},sub[12][BLK]={{0}};
    if(!channel)for(int i=0;i<BLK;i++)now[i]=.5;
    for(int j=0;j<J;j++){
        for(int k=0;k<12;k++){
            double f=F[j][k];
            for(int i=0;i<BLK;i++)sub[k][i]+=f*now[i];
        }
        if((j&127)==127){
          for(int k=0;k<12;k++)for(int i=0;i<BLK;i++){tot[k][i]+=sub[k][i];sub[k][i]=0;}
        }
        const double z=channel?O[channel-1][j]:0;
        for(int i=0;i<BLK;i++){
            double t=(B[j]-en[i]*Q[j])*now[i]-A[j]*prev[i]-z;
            prev[i]=now[i];now[i]=t;
        }
    }
    for(int i=0;i<BLK;i++){
        double *p=res+i*42+14*channel;p[0]=now[i];p[1]=prev[i];
        for(int k=0;k<12;k++)p[k+2]=tot[k][i]+sub[k][i];
    }
}
void many(int n,const double *e,double *ans){
    assert(n%BLK==0);
    for(int a=0;a<n;a+=BLK)for(int b=0;b<3;b++)block(b,e+a,ans+42*a);
}
/* Reescritura compensada. Para p cercano a los extremos el factor alternante
   se absorbe en el campo y se propaga la primera diferencia. */
void few(int n,const LD *ef,const int *sign,LD *out){
    for(int t=0;t<n;t++){
        int s=sign[t];
        for(int b=0;b<3;b++){
            LD x=b?0:.5L,h=0,g[12]={0};int sg=1;
            for(int j=0;j<J;j++){
                LD v=sg*x;
                for(int k=0;k<12;k++)g[k]+=v*ff[j][k];
                LD y=j+.5L;
                LD wp;
                if(j==0)wp=s*(4-(s==1?ef[t]:4-ef[t])*dd[j])-aa[j+1];
                else{
                   LD d=4*y*y;
                   wp=-8/(d*(d-4)) - (s==1 ? 0 : 2/(3*y*y)) - ef[t]*dd[j];
                }
                h=(aa[j]*h+wp*x-(b?sg*s*oo[b-1][j]:0))/aa[j+1];
                x+=h;sg*=s;
            }
            *out++=sg*x;*out++=sg*s*(x-h);
            for(int k=0;k<12;k++)*out++=g[k];
        }
    }
}
static double LA[NJ],LB[NJ],LQ[NJ],LO[2][NJ];
void highprep(){
    for(int j=0;j<J;j++){
        LD inv=1-1.L/(4.L*(j+1)*(j+1));
        LA[j]=aa[j]*inv-A[j]; LB[j]=bb[j]*inv-B[j]; LQ[j]=dd[j]*inv-Q[j];
        for(int k=0;k<2;k++)LO[k][j]=oo[k][j]*inv-O[k][j];
    }
}
static void improved(int ch,const double*restrict en,const double*restrict el,double *restrict res){
    double pp[BLK]={0},x[BLK]={0},lp[BLK]={0},lx[BLK]={0};
    double h[12][BLK]={{0}},s[12][BLK]={{0}};
    if(!ch)for(int i=0;i<BLK;i++)x[i]=.5;
    for(int j=0;j<J;j++){
        for(int k=0;k<12;k++){
            double f=F[j][k];
            for(int i=0;i<BLK;i++)s[k][i]+=f*x[i];
        }
        if((j&63)==63) for(int k=0;k<12;k++)for(int i=0;i<BLK;i++){h[k][i]+=s[k][i];s[k][i]=0;}
        const double z=ch?O[ch-1][j]:0,lz=ch?LO[ch-1][j]:0;
        for(int i=0;i<BLK;i++){
            double r=B[j]-en[i]*Q[j];
            double off=(B[j]-r);
            double acc=(B[j]-(r+off))+fma(-en[i],Q[j],off)+LB[j]-en[i]*LQ[j]-el[i]*Q[j];
            double xa=r*x[i],xb=-A[j]*pp[i];
            double z0=xa+xb,t0=z0-xa;
            double e0=xa-(z0-t0)+(xb-t0);
            double mid=z0-z,tt=mid-z0,e1=(z0-(mid-tt))+(-z-tt);
            double cor=(e0+e1)+(fma(r,x[i],-xa)+fma(-A[j],pp[i],-xb))+
                (acc*x[i]+r*lx[i]-LA[j]*pp[i]-A[j]*lp[i]-lz);
            double y=mid+cor;
            pp[i]=x[i];lp[i]=lx[i];x[i]=y;lx[i]=(mid-y)+cor;
        }
    }
    for(int i=0;i<BLK;i++){
        double *p=res+i*42+14*ch;p[0]=x[i];p[1]=pp[i];
        for(int k=0;k<12;k++)p[k+2]=h[k][i]+s[k][i];
    }
}
void plus(int n,const double *e,const double *de,double *ans){
    assert(n%BLK==0);
    for(int a=0;a<n;a+=BLK)for(int b=0;b<3;b++)improved(b,e+a,de+a,ans+42*a);
}

/* Integración de Laplace de la salida y de las dos continuaciones geométricas.
   La tangente del extremo se conserva al restar 1 en las exponenciales. */
void lap(int N,int n,const LD *ps,const LD *rho,Cq *result){
    assert(n<=78);
    for(int v=0;v<N;v++){
        LD p=ps[v],s=sinl(p),c=cosl(p),e=4*sinl(p/2)*sinl(p/2);
        Cq z=c+I*s,zi=c-I*s;
        Cq state[8]={0,1,0,0,1,0,0,1},q[2],qm[2],total[4]={1,0,0,0};
        LD first=fminl(1.L,J*s*.3L);
        for(int l=0;l<2;l++){
            q[l]=rho[l]*z;
            qm[l]=(rho[l]>0?1-rho[l]+rho[l]*e/2:1+rho[l]-2*rho[l]*cosl(p/2)*cosl(p/2))-I*rho[l]*s;
            total[2+l]=q[l]/qm[l];
            first=fminl(first,J*cabsl(qm[l])*.3L);
        }
        LD a=0;
        Cq seq[8][80],D[80],G[80],U[2][80];LD Ep[80],Em[80];
        while(a<74){
            LD H=a>0?a*.45L:first;
            int shift=a==0;
            LD ep=expm1l(a/J),em=expm1l(-a/J);
            Ep[0]=1+ep;Em[0]=1+em;
            D[0]=J*(LD)J*(c*ep*(-em)-I*s*(ep-em));
            for(int j=1;j<=n+1;j++){
                Ep[j]=Ep[j-1]*H/(j*J);Em[j]=-Em[j-1]*H/(j*J);
                LD x=H/J;
                D[j]=(zi*Ep[j]+z*Em[j])*J*J;
                if(j==1)D[j]=H*J*(c*(ep-em)-I*s*(2+ep+em));
            }
            for(int k=0;k<8;k++)seq[k][0]=state[k];
            Cq den=1.L/D[shift],dq[2]={1.L/(qm[0]+ep),1.L/(qm[1]+ep)};
            for(int j=0;j<=n;j++){
                LD h=H/(j+1);
                seq[0][j+1]=h*seq[1][j];
                seq[2][j+1]=h*seq[3][j];
                seq[3][j+1]=h*seq[4][j];
                seq[5][j+1]=h*seq[6][j];
                seq[6][j+1]=h*seq[7][j];
                int k=j+shift;
                Cq num=e/6*seq[0][k]-(2-e/3)/(4*J)*seq[2][k]+z/(2*J)*seq[5][k];
                for(int l=1;l<=j&&l<=12;l++)num-=G[j-l]*D[l+shift];
                G[j]=num*den;
                seq[1][j+1]=h*G[j];
                seq[4][j+1]=h*(G[j]-seq[4][j]/(2*J));
                Cq m=G[j]*Em[0];
                for(int l=1;l<=j&&l<=12;l++)m+=G[j-l]*Em[l];
                seq[7][j+1]=h*(m-3*seq[7][j]/(2*J));
                for(int x=0;x<2;x++){
                    Cq right=q[x]*G[j];
                    for(int l=1;l<=j&&l<=12;l++)right-=U[x][j-l]*Ep[l];
                    U[x][j]=right*dq[x];
                }
            }
            for(int k=0;k<8;k++){
                Cq v=0;for(int j=n;j>=0;j--)v+=seq[k][j];state[k]=v;
            }
            LD g0=H*expl(-a-H),g1=g0*expl(-(a+H)/J),w0=0,w1=0;
            for(int j=2*n+120;j>=0;j--){
                w0=(g0+H*w0)/(j+1);w1=(g1+H*(1+1.L/J)*w1)/(j+1);
                if(j>n)continue;
                total[0]+=w0*G[j];total[1]+=(w1-w0)*G[j];
                total[2]+=w0*U[0][j];total[3]+=w0*U[1][j];
            }
            a+=H;
        }
        *result++=z*(1+total[1]/total[0]);
        *result++=total[2]/total[0];*result++=total[3]/total[0];
        *result++=total[0];
    }
}

