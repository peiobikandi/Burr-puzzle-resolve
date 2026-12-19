import sys
sys.path.insert(0,'/tmp')
import solve_burr_task as b
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sol=b.solutions[0]
cs={p:set(b.embed(p,b.slots[s],r,t)) for s,p,r,t in sol}
colors={1:'#8650ad',2:'#d25043',3:'#009fa9',4:'#287cbc',5:'#47a052',6:'#efa333'}
name={1:'E',2:'D',3:'F',4:'A',5:'C',6:'B'}
order=[6,2,4,5,3,1]
vecs=[None,(1,0,0),(0,0,1),(0,0,1),(0,1,0),(-1,0,0)]

def draw(ax, members, moving=None, shift=(0,0,0), arrow=None):
 csets={}
 for p in members:
  ds=shift if p==moving else (0,0,0)
  csets[p]={(x+ds[0],y+ds[1],z+ds[2]) for x,y,z in cs[p]}
 all_pts=set().union(*csets.values())
 mins=[min(v[k] for v in all_pts)-1 for k in range(3)]
 maxs=[max(v[k] for v in all_pts)+2 for k in range(3)]
 dims=[maxs[k]-mins[k] for k in range(3)]
 mask=np.zeros(dims,dtype=bool);col=np.empty(dims,dtype=object)
 for p,items in csets.items():
  for cell in items:
   idx=tuple(cell[k]-mins[k] for k in range(3));mask[idx]=True;col[idx]=colors[p]
 ax.voxels(mask,facecolors=col,edgecolor='#554e49',linewidth=.45,shade=True)
 if arrow and moving:
  # Arrow next to the moved piece, directed toward its target.
  pts=np.array(list(csets[moving]),dtype=float)-np.array(mins)
  center=pts.mean(axis=0)+.5
  d=np.array(arrow,dtype=float)
  # offset above the object to keep the direction visible
  center[2]+=1.7
  ax.quiver(*center,*(d*2.7),color='#181818',linewidth=2,arrow_length_ratio=.3)
 ax.view_init(elev=25,azim=-59)
 ax.set_box_aspect(dims)
 ax.set_axis_off()

for i,p in enumerate(order):
 fig=plt.figure(figsize=(10.2,4.0),facecolor='white')
 ax=fig.add_subplot(121,projection='3d',proj_type='ortho')
 if i==0:
  draw(ax,[p]);ax.set_title('Coloca B de pie',fontsize=14,fontweight='bold',pad=-4)
 else:
  d=vecs[i];shift=tuple(-4*t for t in d)
  draw(ax,order[:i+1],moving=p,shift=shift,arrow=d)
  ax.set_title('ANTES: acerca la pieza nueva',fontsize=14,fontweight='bold',pad=-4)
 ax2=fig.add_subplot(122,projection='3d',proj_type='ortho')
 draw(ax2,order[:i+1])
 ax2.set_title('DESPUÉS: comprueba la posición',fontsize=14,fontweight='bold',pad=-4)
 fig.subplots_adjust(left=.01,right=.99,top=.93,bottom=.01,wspace=.02)
 fig.savefig(f'/tmp/burr_step_{i+1}.png',dpi=180,facecolor='white')
 plt.close(fig)
