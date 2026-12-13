"""Reintegra las envolventes exteriores con la cuerda local a cada costura.
Cota absoluta de un cruce físico, no contraste firmado ni nueva partida."""
import types
from verificar import *
from enlace_fisico import main as oldmain
def junta(edge,m):
    H=I('.000012');p=I('.02') if edge=='masa' else iv.pi-I('.02')
    return p-H,p+H,theta(p-I('.75')*H,m),theta(p+I('.75')*H,m)
def bloque(a,b,x,y):
    if hi(b)<=lo(x) or lo(a)>=hi(y):return [(a,b)]
    res=[]
    if lo(a)<lo(x):res.append((a,x))
    if hi(b)>hi(y):res.append((y,b))
    return res
def mod(path):
    s=path.read_text()
    original='ig=I(1000)*(iv.sqrt(m*m+6400)+freq)/gap'
    assert s.count(original)==1
    s=s.replace('def item(g,con,data,m):','def item(g,con,data,m,local=None):').replace(original,original+' if local is None else local')
    z=types.ModuleType('integral_cuerda');exec(compile(s,str(path),'exec'),z.__dict__)
    mp.mp.dps=160;iv.dps=138
    return z
def main():
    repo,ev,dest=map(Path,sys.argv[1:4])
    B=repo/'checkpoints/Reserva/proyector_origen_real_20261208'
    root=B/'balance_B_corregido_20261212';base=root/'evidencia'
    z=mod(root/'integral.py')
    data=read(base/'FUENTES_LEJANAS.json');z.IVOBS=data['observadores']
    report=read(dest/'CRUCE_FISICO.json')
    tail=terminal(B)
    result={}
    total={k:{m:I(0) for m in ('E','Q','M')} for k in ('Y_Z','Z_Y')}
    for edge in ['masa','alto']:
        P=read(ev/f'ENVOLVENTE_{edge}.json')['intervalos']
        sums={k:[I(0) for i in range(3)] for k in data['datos']}
        p0,p1,_,_=junta(edge,1)
        cortes=[I(0),I('.01'),p0,p1,I('.05'),iv.pi-I('1e-4')] if edge=='masa' else [I(0),p0,p1,iv.pi-I('1e-4')]
        secciones=[[I(0) for j in range(3)] for i in range(len(cortes)-1)]
        for g,a,b in z.grid(4):
            for j,(cl,cr) in enumerate(zip(cortes,cortes[1:])):
             lo0=max(lo(a),lo(cl));hi0=min(hi(b),hi(cr))
             if lo0>=hi0:continue
             start=a if lo(a)>=lo(cl) else cl
             end=b if hi(b)<=hi(cr) else cr
             for l,r in bloque(start,end,p0,p1):
                if hi(r-l)<mp.mpf('1e-125'):continue
                arg=z.param(g,l,r)
                val={}
                for m in (1,100):
                    _,_,thl,thr=junta(edge,m)
                    diff=thl-theta(r,m) if hi(r)<=hi(p0) else theta(l,m)-thr
                    dist=2*iv.sin(diff/2)
                    big(dist,0)
                    val[m]=1/dist
                for key,state in data['datos'].items():
                    m=1 if key.endswith('/Phi') else 100
                    terms=z.item(g,arg,state,m,val[m])
                    for i in range(3):
                        sums[key][i]+=sum(v[i] for v in terms)
                        if key=='adelantada/Phi':secciones[j][i]+=sum(v[i] for v in terms)
        result[edge]={}
        for name,val in sums.items():
            pulse,field=name.split('/')
            A,bb,k0,dt,w=geometry(edge,field)
            vv,uu,xx=val
            J=dict(R=xx,L=I('1.001')*xx,U=uu,V=vv)
            p=[]
            for f in ('R','L'):
                s=[P['/'.join((field,str(sig),f,pulse,))] for sig in (-1,1)]
                u=bigger(*(I(k['maximo']) for k in s));der=bigger(*(I(k['derivada_t']) for k in s))
                p.append((2*iv.sqrt(bb)*u,2*(der+6*u)/iv.sqrt(A)))
            Y=norms(*p,w);g=I(1) if field=='Phi' else I('.5')
            cases={}
            for met,f,other in [('E','U','V'),('M','U','V'),('Q','L','R')]:
                if met=='Q' and field=='chi':continue
                for orient,F,G in [('Y_Z',f,other),('Z_Y',other,f)]:
                    n,nd=Y[F]
                    dd=(c+2*h)*n+h*nd if met=='M' else n
                    remote=2*h*C*(2 if met=='Q' else g)*iv.sqrt(4*bb)*dd*(J[G]+tail/dt)
                    local=I(report['renglones'][pulse][field][edge][orient][met]['panel'])
                    total[orient][met]+=remote+local
                    cases.setdefault(orient,{})[met]=dict(exterior=snap(remote),panel=snap(local))
            result[edge][name]=dict(J=[snap(t) for t in val],cruces=cases)
        result[edge]['tramos_adelantada_Phi']=[dict(p0=box(a),p1=box(b),J_V_U_X=list(map(snap,s))) for a,b,s in zip(cortes,cortes[1:],secciones)]
        print(edge,[(k,[snap(t) for t in s]) for k,s in sums.items()],flush=True)
    save(dest/'CUERDA_LOCAL.json',dict(filas=result,total={o:{k:snap(a) for k,a in dd.items()} for o,dd in total.items()},
        total_M=snap(total['Y_Z']['M']+total['Z_Y']['M']),mismo_cruce_que_CRUCE_FISICO=True,intervalo_simetrico=True,
        no_se_suma_a_banda_B=True,precision_objetivo='6.99e-8 E·tau (comparador condicionado, no margen exclusivo)'))
if __name__=='__main__':main()
