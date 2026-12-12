/* Weyl abierto del Jacobi FV radial. Discos complejos en coordenadas de
   la función generadora. No integra trayectorias físicas ni usa una pared. */
#include <algorithm>
#include <array>
#include <cfloat>
#include <cmath>
#include <complex>
#include <cstdio>
#include <limits>
#include <stdexcept>

using R = long double;
using C = std::complex<R>;
using std::array;
constexpr R eps = 128*LDBL_EPSILON;
constexpr R floor_pad = 1e-150L;
constexpr int K = 48;
static_assert(LDBL_MANT_DIG >= 63, "se necesita long double extendido");

static R above(R x) {return x*(1+eps)+floor_pad;}
static R below(R x) {return x*(1-eps)-floor_pad;}
static R mod(C z) {return sqrtl(z.real()*z.real()+z.imag()*z.imag());}
struct Ball {
    C c{};
    R r=0;
    Ball()=default;
    Ball(R x):c(x,0) {}
    Ball(C z,R rad):c(z),r(rad) {}
};
static R upper(Ball a){return above(mod(a.c))+a.r+eps*a.r+floor_pad;}
static Ball widen(Ball a,R radius) {a.r=above(a.r+radius); return a;}
static Ball operator+(Ball a,Ball b){
    return {a.c+b.c,above(a.r+b.r+eps*(mod(a.c)+mod(b.c)))};
}
static Ball operator-(Ball a){return {-a.c,a.r};}
static Ball operator-(Ball a,Ball b){return a+(-b);}
static Ball operator*(Ball a,Ball b){
    R x=above(mod(a.c)),y=above(mod(b.c));
    return {a.c*b.c,above(x*b.r+y*a.r+a.r*b.r+eps*x*y)};
}
static Ball inverse(Ball a){
    R l=below(mod(a.c)), sep=below(l-a.r);
    if(!(sep>0))throw std::runtime_error("disco divisor contiene cero");
    const R d=a.c.real()*a.c.real()+a.c.imag()*a.c.imag();
    C inv=std::conj(a.c)/d;
    return {inv,above(a.r/(l*sep)+eps/l)};
}
static Ball operator/(Ball a,Ball b){return a*inverse(b);}
static Ball scale(Ball a,R x){
    return {a.c*x,above(fabsl(x)*(a.r+eps*mod(a.c)))};
}
static Ball point(C c){return {c,0};}
static Ball expm1_center(R k){
    Ball z=point(C(0,k)),t=z,s=t;
    for(int j=2;j<=10;j++){t=scale(t*z,1.L/j);s=s+t;}
    // |k| < 0.001 for all inputs. The decimal center has its own input disk.
    return widen(s,1e-39L);
}

struct Rec {Ball a,b,d;};
struct State {Ball y,v,integral;};
struct Step {R x,h; Ball b0,b1,b2,b3,b4,b5; bool singular; R q;};

// Taylor recurrence in t=(x_new-x)/h. At x=0 use its regular Frobenius row.
static Step coefficients(Rec z,R x,R h){
    Step p{};p.x=x;p.h=h;p.singular=(x==0);p.q=.6L;
    Ball H=h;
    if(p.singular){
        Ball ratio=H/z.a;
        p.b0=ratio*(1+z.a); p.b1=ratio*z.b; p.b2=ratio*H; p.b3=ratio*z.d;
        R A=upper(p.b0)+upper(p.b1)/((K-1.L)*(K-1.L)), B=upper(p.b2);
        if(above(A/p.q+B/(p.q*p.q))>=1)throw std::runtime_error("cola de Frobenius");
    }else{
        Ball X=x, t=H/X, u=-H/(1-X), v=-H/(z.a-X);
        p.b0=t+u+v; p.b1=t*u+t*v+u*v; p.b2=t*u*v;
        Ball H2P=H*H/(X*(1-X)*(z.a-X));
        p.b3=(X-z.b)*H2P; p.b4=z.d*H2P; p.b5=t;
        R A=upper(p.b0),B=upper(p.b1)+upper(p.b3)/((K-1.L)*(K-1.L)),D=upper(p.b2);
        if(above(A/p.q+B/(p.q*p.q)+D/(p.q*p.q*p.q))>=1)
            throw std::runtime_error("cola de Taylor");
    }
    return p;
}

static State flow(const Step &p,Ball y,Ball v){
    array<Ball,K+1> c{};c[0]=y;
    if(p.singular){
        c[1]=p.b1*y+p.b3;
        for(int n=1;n<K;n++){
            R j=n, den=(j+1)*(j+1);
            c[n+1]=scale((scale(p.b0,j*(j+1))+p.b1)*c[n]-scale(p.b2,j*j)*c[n-1],1/den);
        }
    }else{
        c[1]=p.b5*v;
        for(int n=0;n<K-1;n++){
            R j=n;
            Ball rhs=(n==0?p.b4:Ball(0))-scale(p.b0,(j+1)*(j+1))*c[n+1]
                      -(scale(p.b1,j*(j+1))+p.b3)*c[n];
            if(n)rhs=rhs-scale(p.b2,j*j)*c[n-1];
            c[n+2]=scale(rhs,1/((j+1)*(j+2)));
        }
    }
    Ball yy{},vv{},integ{};
    // The last three coefficients seed a geometric majorant for either recurrence.
    R q=p.q,tail=above(std::max({upper(c[K]),q*upper(c[K-1]),q*q*upper(c[K-2])}));
    for(int n=K;n>=0;n--){
        yy=yy+c[n]; vv=vv+scale(c[n],n); integ=integ+scale(c[n],1.L/(n+1));
    }
    yy=widen(yy,above(tail*q/(1-q)));
    vv=widen(vv,above(tail*q*((K+1)-K*q)/((1-q)*(1-q))));
    integ=widen(integ,above(tail*q/(1-q)));
    return {yy,scale(vv,(p.x+p.h)/p.h),scale(integ,p.h)};
}
using Vec=array<Ball,2>;
using Mat=array<Vec,2>;
static Vec mv(const Mat &a,const Vec &v){
    return {a[0][0]*v[0]+a[0][1]*v[1],a[1][0]*v[0]+a[1][1]*v[1]};
}
static Mat multiply(const Mat &a,const Mat &b){
    Mat t{};
    for(int i=0;i<2;i++)for(int j=0;j<2;j++)
        t[i][j]=a[i][0]*b[0][j]+a[i][1]*b[1][j];
    return t;
}
static Mat invert(const Mat &a){
    Ball d=inverse(a[0][0]*a[1][1]-a[0][1]*a[1][0]);
    Mat m{{{a[1][1]*d,-a[0][1]*d},{-a[1][0]*d,a[0][0]*d}}};
    return m;
}

// x, target and powers of two are dyadic. All spatial-endpoint and step
// differences below are exact in the working format (Sterbenz lemma).
static R next_x(R x,R target,int dens){
    R exponent=scalbnl(1,ilogbl(x));
    R step=exponent/scalbnl(1,dens);
    return std::min(target,x+step);
}
static State left(Rec z,int init,R target,int dens){
    R x=1.L/16;
    State a=flow(coefficients(z,0,x),Ball(init),Ball(0));
    while(x<target){
        R next=next_x(x,target,dens),h=next-x;
        a=flow(coefficients(z,x,h),a.y,a.v);
        x=next;
    }
    return a;
}
static State right_homogeneous(Rec z,R target,int dens,R &relative_error){
    R x=scalbnl(1,ilogbl(mod(z.a.c))-4);
    State initial=flow(coefficients(z,0,x),Ball(1),Ball(0));
    Vec v0={point(initial.y.c),point(initial.v.c)};
    R cn=above(std::max(mod(v0[0].c),mod(v0[1].c)));
    R er=above(std::max(initial.y.r,initial.v.r));
    Ball integral=initial.integral;
    Mat base{{{Ball(1),Ball(0)},{Ball(0),Ball(1)}}};
    while(x<target){
        R next=next_x(x,target,dens),h=next-x;
        Step p=coefficients(z,x,h);
        State a=flow(p,1,0), b=flow(p,0,1);
        Vec coeff={widen(v0[0],er),widen(v0[1],er)};
        Vec pred=mv(base,coeff);
        integral=integral+a.integral*pred[0]+b.integral*pred[1];
        Mat tr{{{a.y,b.y},{a.v,b.v}}},ex=multiply(tr,base),nom{},delta{};
        for(int i=0;i<2;i++)for(int j=0;j<2;j++){
            nom[i][j]=point(ex[i][j].c);
            delta[i][j]=Ball(C(0,0),ex[i][j].r);
        }
        Mat perturb=multiply(invert(nom),delta);
        R eta=above(std::max(upper(perturb[0][0])+upper(perturb[0][1]),
                             upper(perturb[1][0])+upper(perturb[1][1])));
        er=above(er+eta*(cn+er));
        base=nom;x=next;
    }
    Vec f=mv(base,Vec{widen(v0[0],er),widen(v0[1],er)});
    relative_error=er;
    return {f[0],f[1],integral};
}

static Ball calc(R k,R radius,int path,R &variation){
    if(!(k>7.0e-7L&&k<1.01e-4L&&radius>=0&&radius<3e-6L))
        throw std::runtime_error("fuera de la banda");
    radius=above(radius+eps*k);
    Ball e1=widen(expm1_center(-k),above(radius/(1-radius)));
    Ball e2=widen(expm1_center(-2*k),above(2*radius/(1-2*radius)));
    Ball d=1+e1,s=1+e2,b=scale(1+e2-e1,1.L/3);
    R x=path==0?.5L:.4375L, v=1-x;
    int dens=path==0?3:4;
    State l0=left({s,b,0},1,x,dens);
    State l1=left({s,b,d},0,x,dens);
    State h=right_homogeneous({-e2,1-b,0},v,dens,variation);
    Ball P=Ball(x)*Ball(1-x)*(s-x);
    auto wr=[&](const State &y){return P*(scale(y.v,1/x)*h.y+y.y*scale(h.v,1/v));};
    return -(wr(l1)+d*h.integral)/(4800*wr(l0));
}

// API for real center and complex parameter disk. Double conversion expands
// the radius to include both rounded center components and its own rounding.
extern "C" int open_weyl(double k,double radius,int path,double *out){
    try{
        R variation=0;
        Ball b=calc((R)k,(R)radius,path,variation);
        double x=(double)b.c.real(),y=(double)b.c.imag();
        R r=b.r+fabsl((R)x-b.c.real())+fabsl((R)y-b.c.imag());
        out[0]=x;out[1]=y;out[2]=nextafter((double)above(r),INFINITY);
        out[3]=nextafter((double)above(variation),INFINITY);
        return 1;
    }catch(const std::exception &e){std::snprintf(nullptr,0,"%s",e.what());return 0;}
}
