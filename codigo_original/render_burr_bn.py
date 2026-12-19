import sys
sys.path.insert(0,'/tmp')
import solve_burr_task as b
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sol=b.solutions[0]
cs={p:{(-1-x,y,z) for x,y,z in b.embed(p,b.slots[s],r,t)} for s,p,r,t in sol}
order=[6,2,4,5,3,1]
letters={1:'E',2:'D',3:'F',4:'A',5:'C',6:'B'}
vecs=[None,(-1,0,0),(0,0,1),(0,0,1),(0,1,0),(1,0,0)]

def draw(ax,members,highlight,moving=None,shift=(0,0,0)):
    csets={}
    for p in members:
        ds=shift if p==moving else (0,0,0)
        csets[p]={(x+ds[0],y+ds[1],z+ds[2]) for x,y,z in cs[p]}
    all_pts=set().union(*csets.values())
    mins=[min(v[k] for v in all_pts)-1 for k in range(3)]
    maxs=[max(v[k] for v in all_pts)+2 for k in range(3)]
    dims=[maxs[k]-mins[k] for k in range(3)]
    mask=np.zeros(dims,dtype=bool);col=np.empty(dims,dtype=object); piece_at={}
    for p,items in csets.items():
        for cell in items:
            idx=tuple(cell[k]-mins[k] for k in range(3));mask[idx]=True
            col[idx]='#eeeeee' if p==highlight else '#ffffff'
            piece_at[idx]=p
    artists=ax.voxels(mask,facecolors=col,edgecolor='#111111',linewidth=.75,shade=False)
    for idx,artist in artists.items():
        if piece_at[idx]==highlight:
            artist.set_hatch('////')
    ax.view_init(elev=25,azim=-121)
    ax.set_box_aspect(dims)
    ax.set_axis_off()

def movement_arrow(ax,step):
    if step in (3,4): start,end=(.09,.24),(.09,.60)
    elif step in (2,5): start,end=(.75,.84),(.37,.84)
    elif step==6: start,end=(.25,.84),(.63,.84)
    else: return
    ax.annotate('',xy=end,xytext=start,xycoords='axes fraction',
                arrowprops=dict(arrowstyle='-|>',color='#111111',lw=2.8,mutation_scale=17),
                annotation_clip=False,zorder=10000)

for i,p in enumerate(order):
    fig=plt.figure(figsize=(10.2,4.0),facecolor='white')
    ax=fig.add_subplot(121,projection='3d',proj_type='ortho')
    if i==0:
        draw(ax,[p],highlight=p)
        ax.set_title('PIEZA B: colócala así',fontsize=14,fontweight='bold',pad=-4)
    else:
        d=vecs[i];shift=tuple(-4*t for t in d)
        draw(ax,order[:i+1],highlight=p,moving=p,shift=shift)
        movement_arrow(ax,i+1)
        ax.set_title(f'ANTES: coloca {letters[p]} (rayada)',fontsize=14,fontweight='bold',pad=-4)
    ax2=fig.add_subplot(122,projection='3d',proj_type='ortho')
    draw(ax2,order[:i+1],highlight=p)
    ax2.set_title(f'DESPUÉS: {letters[p]} queda rayada',fontsize=14,fontweight='bold',pad=-4)
    fig.subplots_adjust(left=.01,right=.99,top=.93,bottom=.01,wspace=.02)
    fig.savefig(f'/tmp/burr_bn_step_{i+1}.png',dpi=180,facecolor='white')
    plt.close(fig)
