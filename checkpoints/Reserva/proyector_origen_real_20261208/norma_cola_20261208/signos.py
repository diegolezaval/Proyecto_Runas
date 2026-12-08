"""Sturm/Schur enclosure of the two registered collar zeros in rho."""
def coupled(q, h, l, r, x):
    s=(q+1/q-2)/h**2
    dl=s+l[0]+r[0]-l[0]*q*x[0]/(x[0]-h)
    for i in range(1,160):
        dl=s+l[i]+r[i]-l[i]*r[i-1]/dl
    dr=s+l[239]+r[239]-r[239]*q*x[239]/x[240]
    for i in range(238,159,-1):
        dr=s+l[i]+r[i]-r[i]*l[i+1]/dr
    return 1-(r[159]*l[160])/(dl*dr)
def check():
    import mpmath as mp
    mp.mp.dps=72
    # Endpoints are exact terminating rationals; arithmetic through mpmath.iv
    # encloses every division in the associated narrow interval, so a sign
    # change does not arise from a singular continued fraction denominator.
    from mpmath import iv
    iv.dps=75
    h=iv.mpf(1)/40
    x=[60+(j-160+iv.mpf(1)/2)*h for j in range(241)]
    l=[(z-h/2)**2/(h*h*(z*z+h*h/12)) for z in x]
    r=[(z+h/2)**2/(h*h*(z*z+h*h/12)) for z in x]
    rec={}
    for name,lo,hi in [
      ('inferior','.9999999999980490314196219063884','.9999999999980490314196219063886'),
      ('superior','-.9999856157203378397624676894358','-.9999856157203378397624676894356')]:
        try:
            broad=coupled(iv.mpf([lo,hi]),h,l,r,x)
            a=coupled(iv.mpf(lo),h,l,r,x)
            b=coupled(iv.mpf(hi),h,l,r,x)
        except (ArithmeticError,ValueError) as e:
            raise RuntimeError('Pivote no certificado') from e
        # An interval division through zero in iv would produce an unbounded
        # enclosure, not a reliable finite change of sign.
        assert mp.isfinite(broad.a) and mp.isfinite(broad.b), (name,broad)
        assert (a.a>0 and b.b<0) or (a.b<0 and b.a>0), (name,a,b)
        rec[name]=dict(intervalo=[lo,hi],signos=[1 if a.a>0 else -1,1 if b.a>0 else -1])
    return rec
