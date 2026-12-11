/* FV regular/inward matching in the positive exterior. Binary128. */
#include "espectral.c"
static I pot2(int j){
    const Q d=3*(Q)j*j+3*(Q)j+1;
    return divi(sub(prod(delta,exact(d)),exact(3200)),exact(192000));
}
int shape2(int J,int M,const char *l,const char *r,double *out){
    free(column); column=calloc((size_t)J+1,sizeof(*column));
    if(!column||M<=0||M>=2399||J<=2400)return 0;
    length=J;delta=get(l,r);
    I t=get(".998",".998"), one=exact(1);
    I test=sub(sub(divi(delta,exact(1600)),divi(exact(2),exact(3*(Q)J*J))),
               divi(square(sub(one,t)),t));
    if(test.l<=0||pot2(M).l<=0)return 0;
    I next=(I){0,1};
    for(int j=J;j>M;j--){
        I c=mkc(j);
        I R=divi(c,add(c,add(pot2(j),prod(mkc(j+1),sub(one,next)))));
        if(R.l<=0||R.u>=1)return 0;
        column[j]=R;next=R;
    }
    I flux=exact(0);column[0]=one;
    for(int j=0;j<M;j++){
        flux=add(flux,prod(pot2(j),column[j]));
        column[j+1]=add(column[j],divi(flux,mkc(j+1)));
    }
    if(zero(column[M]))return 0;
    for(int j=M+1;j<=J;j++)column[j]=prod(column[j-1],column[j]);
    I sum=exact(0);
    for(int j=0;j<J;j++)sum=add(sum,prod(mkw(j),square(column[j])));
    I tail=divi(prod(square(column[J]),geom_mass(square(t),J)),exact(192000));
    length_norm=(I){dn(sqrtq(sum.l)),up(sqrtq(add(sum,tail).u))};
    write_i(out,length_norm);
    write_i(out+2,divi(neg(column[2399]),length_norm));
    write_i(out+4,divi(column[2400],length_norm));
    return length_norm.l>0;
}
