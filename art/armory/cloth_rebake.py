"""Artist-cut patterns + constrained position-based offline cloth simulation.
Each simulated node is a real exportable skeletal control. The high density textiles follow via bilinear skinning.
No live simulation dependency for mobile playback."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from core import *
hidden=[(o,o.hide_viewport) for o in bpy.data.objects if o.type=="MESH"]
for o,_ in hidden:o.hide_viewport=True
bpy.context.view_layer.update()
PANELS=[];SPECS=[]
def cape(u,t,variant='standard',folds=True):
    isboss=IS_BOSS;top=1.49 if isboss else 1.435
    bottom=.08 if isboss else (.49 if variant=='wayfarer' else .285)
    width=mix(.165 if isboss else .145,.388 if isboss else (.22 if variant=='wayfarer' else .29),smooth(t*.85))
    x=u*width+(.018 if isboss else -.013)*t*t
    y=mix(.116,.29 if isboss else .22,t)+.045*(1-u*u)*sin(pi*t)+.024*t*t
    # nonuniform gathering creases running diagonally from the shoulder seam, broad drape and narrow compression folds.
    if folds:
        for c,a,w,dr in [(-.78,.021,.14,.14),(-.46,-.018,.12,.06),(-.27,.029,.17,-.08),(.03,-.019,.16,.10),(.29,.025,.14,.09),(.66,-.023,.15,-.08),(.85,.016,.12,-.09)]:
            y+=a*(.35+.65*sin(t*pi*.7))*gauss(u,c+dr*t,w*(.69+.58*t))
        y+=.015*gauss(t,.24+.14*u,.07)*(1-abs(u)**3)
    z=mix(top,bottom,t)+t**5*(.07*(abs(u)**2)+.033*sin(u*4.4+1)+.018*sin(u*12+1.2))
    if variant=='wayfarer':z+=.045*t**7*gauss(u,0,.09) # split center of riding coat
    if isboss:z+=t**8*(.042*gauss(u,-.38,.07)+.065*gauss(u,.66,.055))
    return Vector((x,y,z))
def tail(q,front,u,t,variant='standard',folds=True):
    boss=IS_BOSS
    if boss:
        top=1.09;bottom=.105 if front else .12
        xs=[.087,.16,.24,.32] if front else [.15,.20,.29,.355]
        ys=[-.11,-.16,-.12,-.055] if front else [.006,.041,.116,.18]
        ws=[.060,.088,.108,.080] if front else [.071,.10,.115,.078]
    else:
        top=.985;bottom=.45 if front else .37
        xs=[.097,.127,.181,.212] if front else [.140,.196,.238,.286]
        ys=[-.121,-.165,-.164,-.133] if front else [.010,.036,.079,.13]
        ws=[.048,.070,.076,.046] if front else [.071,.093,.105,.070]
    # Cloth grain stretches along a deliberate bias, not a uniform sinusoid.
    x=q*(hermite(xs,t)+u*hermite(ws,t));y=hermite(ys,t)
    sign=-1 if front else 1
    y+=sign*.014*(1-u*u)
    if folds:
        for c,a,w,shift in [(-.74,.012,.16,.16),(-.40,-.010,.14,-.08),(-.09,.016,.18,.15),(.34,-.013,.12,-.15),(.68,.010,.18,.03)]:
            y+=sign*a*(.6+.4*t)*gauss(u,c+t*shift,w)
        y+=sign*.009*gauss(t,.17+.10*u,.055)
        y+=sign*.012*gauss(t,.42-.14*u,.08)*(1-u*u)
    z=mix(top,bottom,t)+t**6*(.029*sin(3*u+q)+.025*abs(u))
    if boss:z+=t**8*(.08*gauss(u,-.60 if q>0 else .45,.13)+.054*gauss(u,.70 if q>0 else -.15,.07))
    return Vector((x,y,z))
def streamer(q,u,t,folds=True):
    if IS_BOSS:
        pts=[Vector((q*.12,.09,1.43)),Vector((q*.20,.15,1.17)),Vector((q*.31,.23,.77)),Vector((q*.39,.32,.30))]
        ws=[.055,.071,.092,.044]
    else:
        pts=[Vector((q*.026,.052,1.50)),Vector((q*.084,.13,1.29)),Vector((q*.15,.23,1.08 if q<0 else 1.17)),Vector((q*.21,.31,.80 if q<0 else .96))]
        ws=[.027,.045,.049,.020] if q<0 else [.024,.036,.038,.017]
    p=hermite(pts,t);p.x+=u*hermite(ws,t);p.z+=.018*u*sin(pi*t)+.024*t**4*u
    if folds:p.y+=.013*gauss(u,-.28+.4*t,.20)-.009*gauss(u,.42-.2*t,.20)
    return p
class Panel:
    def __init__(self,name,fun,parent,nx,ny,kind):
        self.name=name;self.fun=fun;self.parent=parent;self.nx=nx;self.ny=ny;self.kind=kind
        self.rest=np.array([fun(-1+2*i/(nx-1),j/(ny-1),False) for j in range(ny) for i in range(nx)])
        self.names=[f'cloth.{name}.{j:02d}.{i:02d}' for j in range(ny) for i in range(nx)]
        self.frames=[self.basis(self.rest,k) for k in range(nx*ny)]
        self.pinned=np.arange(nx)
        self.edges=[]
        for offsets,stiff in [([(1,0),(0,1)],.96),([(1,1),(-1,1)],.68),([(2,0),(0,2)],.22)]:
            aa=[];bb=[]
            for j in range(ny):
                for i in range(nx):
                    for dx,dy in offsets:
                        if 0<=i+dx<nx and 0<=j+dy<ny:aa.append(j*nx+i);bb.append((j+dy)*nx+i+dx)
            if aa:
                a=np.array(aa);b=np.array(bb);l=np.linalg.norm(self.rest[b]-self.rest[a],axis=1);self.edges.append((a,b,l,stiff))
        for k,n in enumerate(self.names):
            p=Vector(self.rest[k]);F=self.frames[k];d=F.col[1];SPECS.append((n,p,p+d*.055,parent,F.col[2]))
        PANELS.append(self)
    def basis(self,g,k):
        ny,nx=self.ny,self.nx;j,i=divmod(k,nx);ac=Vector(g[j*nx+min(nx-1,i+1)]-g[j*nx+max(0,i-1)]);dn=Vector(g[min(ny-1,j+1)*nx+i]-g[max(0,j-1)*nx+i])
        dn.normalize();ac-=dn*ac.dot(dn);ac.normalize();nn=ac.cross(dn).normalized()
        return Matrix((ac,dn,nn)).transposed()
    def weights(self,u,t):
        x=(u+1)/2*(self.nx-1);y=t*(self.ny-1);i=min(self.nx-2,max(0,int(x)));j=min(self.ny-2,max(0,int(y)));a=x-i;b=y-j
        return {self.names[(j+d)*self.nx+i+c]:w for c,d,w in [(0,0,(1-a)*(1-b)),(1,0,a*(1-b)),(0,1,(1-a)*b),(1,1,a*b)] if w>1e-6}
    def render(self,fun,set_,slot,material,trim,tag,nx=42,ny=74):
        verts=[];faces=[];weights=[];uv=[];mats=[]
        # continuous closed cloth shell, seam thickness real geometry.
        for side in (-1,1):
            for j in range(ny+1):
                t=j/ny
                for i in range(nx+1):
                    u=-1+2*i/nx;p=fun(u,t,True);p.y+=side*.0015;verts.append(tuple(p));weights.append(self.weights(u,t));uv.append((i/nx,1-t))
        stride=(nx+1)*(ny+1)
        for s in (0,1):
            for j in range(ny):
                for i in range(nx):
                    a=s*stride+j*(nx+1)+i;b=a+nx+1;f=(a,a+1,b+1,b);faces.append(f if s==0 else f[::-1]);mats.append(0)
        for j in range(ny):
            for i in (0,nx):
                a=j*(nx+1)+i;b=a+nx+1;faces.append((a,b,b+stride,a+stride));mats.append(1)
        for j in (0,ny):
            for i in range(nx):
                a=j*(nx+1)+i;faces.append((a,a+1,a+1+stride,a+stride));mats.append(1)
        ob=mesh(tag+' • double-sided tailored textile',verts,faces,material,set_,slot,weights,uv,closed=True)
        ob.data.materials.append(bpy.data.materials[trim])
        for p,m in zip(ob.data.polygons,mats):p.material_index=m
        # Thin inset seam ribbons, wider textile border band. They share identical deformations.
        for k in (0,1,2):
            vv=[];ww=[];fs=[];uvs=[]
            count=ny if k<2 else nx
            for j in range(count+1):
                a=j/count
                for b in (0,1):
                    if k<2:u=(-1 if k==0 else 1)*(1-(.038+.034*b));t=a
                    else:u=a*2-1;t=1-(.012+.018*b)
                    p=fun(u,t,True);p.y+=.0020 if self.kind in ('cape','side','streamer') else -.0020
                    vv.append(tuple(p));ww.append(self.weights(u,t));uvs.append((a,b))
                if j>0:
                    a0=(j-1)*2;fs.append((a0,a0+1,a0+3,a0+2))
            mesh(tag+' • inset woven border '+str(k),vv,fs,trim,set_,slot,ww,uvs)
        return ob
cape_panel=Panel('cape',lambda u,t,f:cape(u,t,folds=f),'chest',4,6,'cape')
pans=[]
for q,s in [(1,'L'),(-1,'R')]:
    for front in (True,False):
        kind='front' if front else 'side';p=Panel(kind+s,lambda u,t,f,q=q,front=front:tail(q,front,u,t,folds=f),'pelvis',2,5,kind);pans.append((p,q,s,front))
    p=Panel('stream'+s,lambda u,t,f,q=q:streamer(q,u,t,f),'chest',2,4,'streamer');pans.append((p,q,s,None))
# Simulate in armature space, with moving pinned cloth attachments and collision envelopes.
def target(panel):
    p=rig.pose.bones[panel.parent];A=p.matrix@p.bone.matrix_local.inverted();R=np.array(A.to_3x3());tar=panel.rest@R.T+np.array(A.translation)
    if not IS_BOSS and panel.kind in ('front','side'):
        thigh=rig.pose.bones['thigh.'+panel.name[-1]]
        A=thigh.matrix@thigh.bone.matrix_local.inverted();T=panel.rest@np.array(A.to_3x3()).T+np.array(A.translation)
        depth=np.repeat(np.linspace(0,1,panel.ny),panel.nx)
        follow=(.74 if panel.kind=='front' else .38)*np.minimum(1,depth*2.7)
        tar=tar*(1-follow[:,None])+T*follow[:,None]
    return tar
def spheres():
    out=[]
    for b,rad in [('chest',.140),('spine',.105),('pelvis',.122),('upper_arm.L',.066),('upper_arm.R',.066),('forearm.L',.046),('forearm.R',.046)]+([] if IS_BOSS else [('thigh.L',.116),('thigh.R',.116),('shin.L',.087),('shin.R',.087)]):
        bone=rig.pose.bones[b];out.append((np.array(bone.head),np.array(bone.tail),rad))
    return out
def solve(panel,x,old,tar,caps,dt,frame):
    # semi-implicit Verlet integration, gravity, small ambient drag, elastic directional drape bias.
    nx=panel.nx;N=len(x);inv=np.ones(N);inv[:nx]=0
    depth=np.repeat(np.linspace(0,1,panel.ny),nx)
    for sub in range(3):
        vel=(x-old)*.95;old=x.copy()
        x+=vel+np.array([.095*sin(frame*.16+sub*.19),.045,-5.6])*dt*dt
        x+=(tar-x)*(0.028+.047*(1-depth[:,None])) # material memory/bending, not rigidly prescribed
        for it in range(8):
            for a,b,ls,stiff in panel.edges:
                v=x[b]-x[a];ln=np.linalg.norm(v,axis=1);corr=v*((ln-ls)/np.maximum(ln,1e-6)*stiff/(np.maximum(1,inv[a]+inv[b])))[:,None]
                acc=np.zeros_like(x);cnt=np.zeros(N)
                np.add.at(acc,a,corr*inv[a,None]);np.add.at(acc,b,-corr*inv[b,None]);np.add.at(cnt,a,inv[a]);np.add.at(cnt,b,inv[b])
                x+=acc/np.maximum(1,cnt[:,None])*.96
            for a,b,r in caps:
                d=b-a;tt=np.clip(((x-a)@d)/max(d@d,1e-7),0,1);line=a+tt[:,None]*d;diff=x-line;ll=np.linalg.norm(diff,axis=1);need=np.maximum(0,r+.008-ll)
                # collision response along outward direction. Guard attachment row from correction.
                x+=diff/np.maximum(ll[:,None],1e-5)*need[:,None]*inv[:,None]
            # keep each panel on its intended body side: angular collisions, not intersecting the torso through turns.
            if panel.kind=='cape':
                # reference back plane; preserves silhouette when sprinting or leaning.
                x[:,1]=np.maximum(x[:,1],tar[:,1]-.078)
            if not IS_BOSS:
                # directionally project front tails outside the actual articulated armor,
                # including the space between collision control nodes.
                if panel.kind in ('front','side'):
                    q=1 if panel.name[-1]=='L' else -1
                    for bn,rad in [('thigh.'+panel.name[-1],.135),('shin.'+panel.name[-1],.105)]:
                        b=rig.pose.bones[bn];a0=np.array(b.head);b0=np.array(b.tail);d=b0-a0
                        T=b.matrix@b.bone.matrix_local.inverted()
                        direct=np.array(T.to_3x3()@Vector((0,-1,0) if panel.kind=='front' else (q,0,0)));direct-=d*(direct@d)/max(d@d,1e-6);direct/=max(np.linalg.norm(direct),1e-6)
                        p0=np.clip(((x-a0)@d)/max(d@d,1e-6),0,1)
                        line=a0+p0[:,None]*d;diff=x-line;h=diff@direct
                        lateral=np.linalg.norm(diff-h[:,None]*direct,axis=1)
                        req=np.sqrt(np.maximum(0,rad**2-lateral**2))
                        active=(lateral<rad)&(np.linalg.norm(diff,axis=1)<rad+.13)
                        x+=direct*np.maximum(0,req-h)[:,None]*active[:,None]*inv[:,None]
                x[:,2]=np.maximum(x[:,2],.025)
            x[:nx]=tar[:nx]
    return x,old
def apply(panel,g,prevq,frame):
    parent=rig.pose.bones[panel.parent];par=parent.matrix
    for k,n in enumerate(panel.names):
        p=rig.pose.bones[n]
        R=panel.basis(g,k)@panel.frames[k].inverted()@p.bone.matrix_local.to_3x3()
        target=R.to_4x4();target.translation=Vector(g[k])
        orient=(par@(parent.bone.matrix_local.inverted()@p.bone.matrix_local)).inverted()@target
        loc,rot,scale=orient.decompose()
        if n in prevq and prevq[n].dot(rot)<0:rot.negate()
        p.location=loc;p.rotation_quaternion=rot;p.scale=(1,1,1);prevq[n]=rot.copy()
        p.keyframe_insert(data_path='location',frame=frame,group=n);p.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=n)
for act in list(bpy.data.actions):
    if not act.name.startswith('Armory • '):continue
    print('Baking woven cloth:',act.name,flush=True);rig.animation_data.action=act;start,end=map(int,act.frame_range);scene.frame_set(start)
    states=[]
    targets=[target(p) for p in PANELS];caps=spheres()
    for p,t in zip(PANELS,targets):
        x=t.copy();old=x.copy()
        for i in range(15):x,old=solve(p,x,old,t,caps,1/72,start)
        states.append((x,old))
    frames=[]
    for fr in range(start,end+1):
        scene.frame_set(fr);caps=spheres();vs=[]
        for i,p in enumerate(PANELS):
            tar=target(p)
            x,old=states[i];x,old=solve(p,x,old,tar,caps,1/72,fr);states[i]=(x,old)
            vs.append(x.copy())
        frames.append(vs)
    # Loop clips blend over final few positions to their first cloth state, preserving seamless replay.
    loop=act.name.endswith(('stance','advance'))
    prevq={}
    for idx,fr in enumerate(range(start,end+1)):
        scene.frame_set(fr)
        for i,p in enumerate(PANELS):
            g=frames[idx][i]
            if loop and end-fr<5:g=mix(g,frames[0][i],smooth(1-(end-fr)/5))
            apply(p,g,prevq,fr)
    print('  baked',len(frames),'frames across',len(PANELS),'separate cloth patterns',flush=True)
scene['cloth_method']='Position-based offline cloth; gravity, inertia, structural/shear/bend constraints, animated pinned rows, capsule collisions; baked bones for mobile'
scene['cloth_controls']=len(SPECS)

rig.animation_data.action=bpy.data.actions['Idle • drawn weapon'];scene.frame_set(1)
for o,v in hidden:o.hide_viewport=v
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
