import sys
sys.path.insert(0,'/tmp')
import solve_burr_task as b
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sol=b.solutions[0]
cs={p:{(-1-x,y,z) for x,y,z in b.embed(p,b.slots[s],r,t)} for s,p,r,t in sol}
colors={1:'#8650ad',2:'#d25043',3:'#009fa9',4:'#287cbc',5:'#47a052',6:'#efa333'}
order=[6,2,4,5,3,1]
vecs=[None,(-1,0,0),(0,0,1),(0,0,1),(0,1,0),(1,0,0)]

def draw(ax,members,moving=None,shift=(0,0,0)):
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
    ax.view_init(elev=25,azim=-121)
    ax.set_box_aspect(dims)
    ax.set_axis_off()

def movement_arrow(ax,step):
    if step in (3,4):
        start,end=(.09,.24),(.09,.60)
    elif step in (2,5):
        start,end=(.75,.84),(.37,.84)
    elif step==6:
        start,end=(.25,.84),(.63,.84)
    else:
        return
    ax.annotate('',xy=end,xytext=start,xycoords='axes fraction',
                arrowprops=dict(arrowstyle='-|>',color='#111111',lw=2.8,mutation_scale=17),
                annotation_clip=False,zorder=10000)

for i,p in enumerate(order):
    fig=plt.figure(figsize=(10.2,4.0),facecolor='white')
    ax=fig.add_subplot(121,projection='3d',proj_type='ortho')
    if i==0:
        draw(ax,[p]);ax.set_title('Identifica la pieza B',fontsize=14,fontweight='bold',pad=-4)
    else:
        d=vecs[i];shift=tuple(-4*t for t in d)
        draw(ax,order[:i+1],moving=p,shift=shift)
        movement_arrow(ax,i+1)
        ax.set_title('ANTES: sigue la flecha',fontsize=14,fontweight='bold',pad=-4)
    ax2=fig.add_subplot(122,projection='3d',proj_type='ortho')
    draw(ax2,order[:i+1])
    ax2.set_title('DESPUÉS: comprueba la posición',fontsize=14,fontweight='bold',pad=-4)
    fig.subplots_adjust(left=.01,right=.99,top=.93,bottom=.01,wspace=.02)
    fig.savefig(f'/tmp/burr_step_{i+1}_v3.png',dpi=180,facecolor='white')
    plt.close(fig)
