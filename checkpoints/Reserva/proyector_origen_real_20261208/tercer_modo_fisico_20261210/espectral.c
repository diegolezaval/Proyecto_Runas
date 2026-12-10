/* Third eigenmode; binary128 enclosures in native physical FV geometry. */
#include "sturm.c"
static I *column, length_norm, delta;
static int length;
static I square(I a) {
    Q x=a.l*a.l, b=a.u*a.u;
    return (I){zero(a)?0:dn(min(x,b)),up(max(x,b))};
}
static I ipow(I x,unsigned n) {
    I acc=exact(1);
    for (;n;n>>=1) {if(n&1) acc=prod(acc,x); if(n>1)x=square(x);}
    return acc;
}
static I halfcell(int j) {return exact((Q)j+.5Q);}
static I geom_mass(I x,int j) {
    I w=divi(exact(1),sub(exact(1),x)), v=prod(x,square(w));
    return add(prod(exact(3*(Q)j*j+3*(Q)j+1),w),
           add(prod(exact(6*(Q)j+3),v),prod(exact(3),prod(v,prod(add(exact(1),x),w)))));
}
int eigen(int n,const char *l,const char *r,double *info) {
    free(column); column=calloc((size_t)n+1,sizeof(I)); if(!column)return 0;
    delta=get(l,r); length=n; I t=get(".99999",".99999");
    I check=sub(sub(divi(delta,exact(1600)),divi(exact(2),exact(3*(Q)n*n))),
        divi(square(sub(exact(1),t)),t));
    if(check.l<=0) return 0;
    I running=exact(0), mass=exact(0); column[0]=exact(1);
    for(int j=0;j<n;j++){
        Q J=j;
        mass=add(mass,prod(mkw(j),square(column[j])));
        I mu=divi(sub(prod(delta,exact(3*J*J+3*J+1)),exact(3200)),exact(192000));
        running=add(running,prod(mu,column[j]));
        column[j+1]=add(column[j],divi(running,mkc(j+1)));
    }
    I outside=divi(prod(square(column[n]),geom_mass(square(t),n)),exact(192000));
    length_norm=(I){dn(sqrtq(mass.l)),up(sqrtq(add(mass,outside).u))};
    write_i(info,length_norm);
    write_i(info+2,neg(column[2399]));
    write_i(info+4,column[2400]);
    return length_norm.l>0;
}
void collar(double rho,double norm,const double *f,const double *w,const double *tip,double *out) {
    I r=exact(rho), a=divi(prod(exact(tip[0]),exact(f[0])),halfcell(2240)),
      b=divi(prod(exact(tip[1]),exact(f[239])),halfcell(2479));
    // Positive propagation to the right of the collar; include the odd image.
    I mirror=ipow(r,2241), right=r, s=exact(0);
    for(int j=0;j<length;j++){
        I weight=neg(prod(a,prod(halfcell(j),mirror)));
        if(j>=2480){
            weight=add(weight,prod(b,prod(halfcell(j),right))); right=prod(right,r);
        } else if(j>=2240) weight=add(weight,prod(exact(w[j-2240]),exact(f[j-2240])));
        s=add(s,prod(weight,j%2?neg(column[j]):column[j]));
        mirror=prod(mirror,r);
    }
    I left=r;
    for(int j=2239;j>=0;j--){
        I q=j%2?neg(column[j]):column[j];
        s=add(s,prod(prod(prod(a,halfcell(j)),left),q));
        left=prod(left,r);
    }
    I ratio=prod(exact(fabsq(rho)),get(".99999",".99999"));
    I g=divi(exact(1),sub(exact(1),ratio));
    I tail=prod(prod(exact(ab(column[length])),add(exact(ab(prod(a,mirror))),exact(ab(prod(b,right))))),
        add(prod(halfcell(length),g),prod(ratio,square(g))));
    write_i(out,divi(add(s,(I){-tail.u,tail.u}),exact(norm)));
}
int projection(const double *u,int n,int degree,double *out) {
    const int k=n+degree;
    if(k>=length)return 0;
    I *old=calloc(k+1,sizeof(I)), *new=calloc(k+1,sizeof(I));
    if(!old||!new){free(old);free(new);return 0;}
    for(int j=0;j<n;j++)old[j]=exact(j%2?-u[j]:u[j]);
    for(int t=0;t<degree;t++){
        for(int j=0;j<=n+t;j++){
            Q L=(Q)j*j, R=((Q)j+1)*(j+1);
            I w=prod(exact(L+R),old[j]);
            if(j)w=add(w,prod(exact(L),old[j-1]));
            w=add(w,prod(exact(R),old[j+1]));
            new[j]=divi(prod(exact(.75Q),w),exact(3*(Q)j*j+3*(Q)j+1));
        }
        I *swap=old;old=new;new=swap;
    }
    I s=exact(0);
    for(int j=0;j<k;j++)s=add(s,prod(prod(mkw(j),column[j]),old[j]));
    I unfilter=ipow(divi(exact(6400),add(exact(6400),delta)),degree);
    write_i(out,divi(prod(s,unfilter),length_norm));
    free(old);free(new);return 1;
}
