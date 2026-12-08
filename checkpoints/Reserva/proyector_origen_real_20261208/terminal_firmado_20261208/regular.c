/* Independent physical FV threshold recurrence. y0,p0 specified with y=(-1)^j q. */
#include <math.h>
void reg(int N, const long double *ini,long double*o,long double*nrm){
 long double y=ini[0],flux=ini[1];
 for(int j=0;j<N;j++){
  long double t=j+1;
  o[j]=y;
  nrm[j]=sqrtl((2.L/3)*t*y*y + y*flux + flux*flux/t);
  flux-=(2.L/3)*y;
  y+=flux/(t*t);
 }
}
