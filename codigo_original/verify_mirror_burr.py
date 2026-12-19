import sys
sys.path.insert(0,'/tmp')
import solve_burr_task as b

sol=b.solutions[0]
old={p:set(b.embed(p,b.slots[s],r,t)) for s,p,r,t in sol}
new={p:{(-1-x,y,z) for x,y,z in cells} for p,cells in old.items()}
order=[6,2,4,5,3,1]
vecs=[None,(-1,0,0),(0,0,1),(0,0,1),(0,1,0),(1,0,0)]
occupied=set()
for p,d in zip(order,vecs):
    final=new[p]
    if final&occupied:
        raise ValueError(f'Colisión final de pieza {p}')
    if d:
        for n in range(1,8):
            shifted={(x-n*d[0],y-n*d[1],z-n*d[2]) for x,y,z in final}
            if shifted&occupied:
                raise ValueError(f'Colisión en el desplazamiento de pieza {p}, distancia {n}')
    print(f'pieza {p}: colocación y recorrido sin intersecciones')
    occupied |= final
