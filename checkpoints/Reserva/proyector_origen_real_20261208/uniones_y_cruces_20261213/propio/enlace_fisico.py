"""Cota física para la partición Y (dos ventanas) y Z=complemento-Y.
No sumar el control de error de representación a este presupuesto."""
from verificar import *
def main():
    repo,ev,out=map(Path,sys.argv[1:4])
    B=repo/'checkpoints/Reserva/proyector_origen_real_20261208'
    J0=read(B/'balance_B_corregido_20261212/evidencia/LEJANO_4.json')['filas']
    T=terminal(B)
    panel={p:read(ev/f'ENVOLVENTE_{p}.json')['intervalos'] for p in ('masa','alto')}
    def zero():return {k:I(0) for k in ('E','Q','M')}
    def acc():return {'Y_Z':zero(),'Z_Y':zero()}
    pairs=[('E','U','V'),('Q','L','R'),('M','U','V')]
    results={};joint=acc()
    for pulse in labs:
        results[pulse]={}
        own=acc()
        for field,m in [('chi',100),('Phi',1)]:
            key=f'{pulse}/{field}';gamma=descomp(m)[1]
            vv,uu,xx=map(I,J0[key]['J_V_U_X'])
            JA=dict(R=xx,L=I('1.001')*xx,U=uu,V=vv)
            total=acc();full={}
            for edge,P in panel.items():
                a,b,sep,dist,om=geometry(edge,field)
                Yr=[];Xr=[]
                for face in ('R','L'):
                    z=[P['/'.join([field,str(sig),face,pulse])] for sig in (-1,1)]
                    u=bigger(*(I(k['maximo']) for k in z))
                    d=bigger(*(I(k['derivada_t']) for k in z))
                    n=2*iv.sqrt(b)*u
                    Yr.append((n,2*(d+6*u)/iv.sqrt(a)))
                    Xr.append((n,I(0)))
                YY=norms(*Yr,om);XX=norms(*Xr,om)
                cuts={}
                for l,F,G in pairs:
                    if l=='Q' and field=='chi':continue
                    coeff=h*C*(2 if l=='Q' else gamma)
                    for d,f,g in [('Y_Z',F,G),('Z_Y',G,F)]:
                        n,n1=YY[f]
                        w=n if l!='M' else (c+2*h)*n+h*n1
                        local=2*iv.pi*coeff*w*XX[g][0]
                        ext=2*coeff*iv.sqrt(4*b)*w*(sep*JA[g]+T/dist)
                        total[d][l]+=local+ext
                        cuts.setdefault(d,{})[l]=dict(panel=snap(local),exterior=snap(ext))
                full[edge]=cuts
            for d in total:
                for k in total[d]:
                    own[d][k]+=total[d][k];joint[d][k]+=total[d][k]
            results[pulse][field]=full
        results[pulse]['suma_up']= {d:{k:snap(x) for k,x in row.items()} for d,row in own.items()}
    save(out/'CRUCE_FISICO.json',dict(renglones=results,total={d:{k:snap(x) for k,x in row.items()} for d,row in joint.items()},
         cota_total_M=snap(sum(row['M'] for row in joint.values())),
         dos_sentidos=True,ventana_definida_en_BALANCE=True,
         any_cutoff=True,signed_center_not_evaluated=True,no_suma_otra_vez_EFECTO=True,
         cota_no_asignada_al_saldo=True,cargo_nuevo_linea_3=0))
if __name__=='__main__':main()
