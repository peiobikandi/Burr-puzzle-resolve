import itertools
P={1:[15]*6, 2:[15,12,15,12,12,15], 3:[15,12,8,8,12,15], 4:[15,12,4,12,12,15], 5:[15,10,8,12,14,15], 6:[15,12,8,10,15,15]}

def cells(masks):
 return {(i,j,k) for i,m in enumerate(masks) for j in range(2) for k in range(2) if m&(1<<(j+2*k))}
# each slot maps length i, j and k perpendicular to x/y/z
slots=[(0,(0,1,2)),(0,(0,3,2)),(1,(2,0,1)),(1,(2,0,3)),(2,(1,2,0)),(2,(3,2,0))]
def embed(piece,slot,rev,turn):
 axis,offset=slot; out=set()
 for i,j,k in cells(P[piece]):
  if rev:
   i=5-i
   j=1-j
  for _ in range(turn):j,k=1-k,j
  q=([i,j,k] if axis==0 else [1-j,i,k] if axis==1 else [j,k,i])
  out.add(tuple(q[t]+offset[t] for t in range(3)))
 return out
opts={}
for s,slot in enumerate(slots):
 for p in P:
  unique={}
  for rev in range(2):
   for turn in range(4):
    cs=frozenset(embed(p,slot,rev,turn));unique.setdefault(cs,(rev,turn))
  opts[s,p]=[(c,*v) for c,v in unique.items()]
solutions=[]
def visit(s, used, occupied, selected):
 if s==6:
  solutions.append(selected[:]);return
 for p in P:
  if p in used:continue
  for c,rev,turn in opts[s,p]:
   if not c&occupied:
    visit(s+1,used|{p},occupied|c,selected+[(s,p,rev,turn)])
visit(0,set(),set(),[])
print('volumes',[(p,len(cells(m))) for p,m in P.items()]);print('solutions',len(solutions));print(*solutions[:5],sep='\n')

def paths(sol):
 csets={p: set(embed(p,slots[s],rev,turn)) for s,p,rev,turn in sol}
 axes=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
 def rec(remaining,seq):
  if len(remaining)==1:
   return seq+[(next(iter(remaining)),None)]
  for p in remaining:
   occupied=set().union(*(csets[q] for q in remaining if q!=p))
   for d in axes:
    if all(not ({(x+step*d[0],y+step*d[1],z+step*d[2]) for x,y,z in csets[p]}&occupied) for step in range(1,8)):
     ans=rec(remaining-{p},seq+[(p,d)])
     if ans:return ans
  return None
 return rec(set(csets),[])
print('path:',paths(solutions[0]))
