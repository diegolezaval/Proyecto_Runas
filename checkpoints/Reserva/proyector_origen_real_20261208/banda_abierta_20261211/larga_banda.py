"""Reuse the proved full long-arm jet with a band-appropriate remainder."""
import importlib.util
from mpmath import iv
import mpmath as mp
I=iv.mpf
def hi(x):return mp.mpf(x._mpi_[1])
def box(x):
 a=hi(x)
 return I([-a,a])
def jets(path,rho):
 spec=importlib.util.spec_from_file_location('base_larga',path)
 m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 m.P=30
 return [j for init in ((1,0),(0,1)) for j in m.jet(-rho,*init)]
def evaluate(c,e,de):
 a=d=I(0)
 for v in c[::-1]:d=d*e+a;a=a*e+v
 R=I('1e-8');q=I('.25')
 assert hi(e)<=hi(q*R)
 n=len(c)
 r=I('1e9')*q**n/(1-q)
 rd=I('1e9')*q**(n-1)/R*(n/(1-q)+q/(1-q)**2)
 return a+box(r),(d+box(rd))*de
