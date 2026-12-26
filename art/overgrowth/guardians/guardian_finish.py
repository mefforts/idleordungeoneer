"""Art-directed ecological finish for the existing guardian sculpts.
All growth is fitted to a real native triangle, including interpolated skin
weights. Original sculpt relief, UVs, rigs, actions and landmarks stay intact.
"""
import math, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import sculpt_kit as sk
from sculpt_kit import srgb, mix, grade, clamp, smooth, gauss

FINISH_VERSION=3

def paint_finish(rig,parts):
    name=rig['creature']
    for ob in parts:
        data=ob.data
        attr=data.color_attributes.get('Pigment')
        if not attr or attr.domain!='POINT' or len(data.materials)!=1:continue
        material=data.materials[0].name
        label=ob.name.lower()
        bark='carved weathered wood' in material
        moss='moss and leaves' in material
        stone='moss-weathered stone' in material
        heart='living green heartwood' in material
        ivory='mushroom & ivory' in material
        if not (bark or moss or stone or heart or ivory):continue
        for v in data.vertices:
            x,y,z=v.co
            rgb=tuple(attr.data[v.index].color[:3])
            lum=.2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2]
            # Preserve the original sculpt's painted grain and cavity contrast.
            t=clamp((lum-.016)/.27)
            if bark:
                if name=='root_sentinel':
                    tone=mix('#332e23','#b39b6c',t)
                    algae=.50*gauss(x,-.38,.23)*gauss(z,1.60,.29)+.30*gauss(x,.24,.22)*gauss(z,.52,.24)+.14*gauss(z,2.44,.28)
                    if 'crown' in label or 'bough' in label:algae+=.19
                    tone=mix(tone,mix('#283926','#87985b',t),clamp(algae))
                    if 'mask' in label or 'cheekbone' in label or 'nose crest' in label:
                        tone=mix(tone,mix('#413523','#c6a879',t),.28)
                elif name=='bramble_warden':
                    # Deep burned root with iron-red cutting planes; a pale
                    # muzzle and dark orbital shadow bring the face forward.
                    tone=mix('#211c20','#855238',t)
                    if any(k in label for k in ['thorn','rib bark','armor','scute','ribbon']):
                        tone=mix(tone,mix('#452926','#b47747',t),.35)
                    if any(k in label for k in ['muzzle','orbital brow','facial mask','cheek tendon']):
                        tone=mix(tone,mix('#382e27','#b5a183',t),.60 if 'muzzle' in label else .32)
                    if 'skull' in label:
                        muzzle=gauss(y,-1.44,.23);tone=mix(tone,mix('#3d362b','#bfa887',t),muzzle*.63)
                else:
                    # Ancient ash-brown wood, pale silvery folding face and
                    # old jade algae running from crown to damp roots.
                    tone=mix('#2e302b','#a5a08b',t)
                    if 'beard' in label or 'facial' in label or 'cheek' in label or 'brow' in label or 'nose' in label:
                        tone=mix(tone,mix('#3f3d34','#c3b99a',t),.45)
                    algae=.45*gauss(z,.38,.28)+.25*gauss(x,-.62,.38)*gauss(z,2.48,.37)+.20*gauss(z,3.58,.42)
                    tone=mix(tone,mix('#263c30','#87956b',t),clamp(algae))
                # Let the unique original warm pigments breathe through the grade.
                rgb=mix(rgb,tone,.78)
            elif moss:
                if name=='root_sentinel':
                    new=mix('#314728','#a6c456',t)
                elif name=='bramble_warden':
                    new=mix('#49302a','#dc8b45',t) if ('bramble leaf' in label or 'petiole' in label) else mix('#303f30','#83904e',t)
                else:
                    new=mix('#203c29','#b4ba68',t)
                rgb=mix(rgb,new,.66)
            elif stone:
                new=mix('#243835','#9daf85',t) if name=='root_sentinel' else mix('#33343b','#97938b',t) if name=='bramble_warden' else mix('#3b4b49','#9eb3a4',t)
                rgb=mix(rgb,new,.65)
            elif heart:
                rgb=mix(rgb,mix('#234334','#b2e283',t),.72)
            elif ivory and name=='bramble_warden' and ('tooth' in label or 'tusk' in label or 'claw' in label):
                rgb=mix(rgb,mix('#695a42','#e3cfaa',t),.65)
            attr.data[v.index].color=(*rgb,1)
        data.update()

class NativeSurface:
    def __init__(self,ob):
        self.ob=ob;self.verts=[v.co.copy() for v in ob.data.vertices]
        ob.data.calc_loop_triangles()
        self.tris=[tuple(t.vertices) for t in ob.data.loop_triangles]
        self.tree=BVHTree.FromPolygons(self.verts,self.tris,all_triangles=True)
        self.lo=Vector([min(v[i] for v in self.verts) for i in range(3)])
        self.hi=Vector([max(v[i] for v in self.verts) for i in range(3)])
    def cast(self,u,v,axis):
        # The selected native part is sampled in a local planar projection.
        # UVs are actual coordinates, not an invented screen attachment.
        j,k=[i for i in range(3) if i!=axis]
        origin=Vector((0,0,0));origin[j]=u;origin[k]=v
        sign=-1 if axis==1 else 1
        origin[axis]=(self.lo[axis]-.8) if sign<0 else (self.hi[axis]+.8)
        direction=Vector((0,0,0));direction[axis]=-sign
        p,n,i,d=self.tree.ray_cast(origin,direction)
        if p is None:return None
        if n.dot(direction)>0:n=-n
        ia,ib,ic=self.tris[i];a,b,c=[self.verts[h] for h in (ia,ib,ic)]
        e0=b-a;e1=c-a;e2=p-a
        uu=e0.dot(e0);vv=e1.dot(e1);uv=e0.dot(e1);d0=e2.dot(e0);d1=e2.dot(e1)
        den=uu*vv-uv*uv
        if abs(den)<1e-12:weights=(1,0,0)
        else:
            w1=(vv*d0-uv*d1)/den;w2=(uu*d1-uv*d0)/den;weights=tuple(max(0,q) for q in (1-w1-w2,w1,w2))
        result={}
        for idx,w in zip((ia,ib,ic),weights):
            for g in self.ob.data.vertices[idx].groups:
                key=self.ob.vertex_groups[g.group].name
                key=key.removeprefix(sk.PREFIX+'_')
                result[key]=result.get(key,0)+w*g.weight
        result=dict(sorted(result.items(),key=lambda q:q[1],reverse=True)[:4])
        total=sum(result.values())
        if total<=0:return None
        return p,n,{k:w/total for k,w in result.items()}
    def patch(self,tag,relative,spread,axis,scale,pal,rng):
        j,k=[i for i in range(3) if i!=axis]
        width=self.hi[j]-self.lo[j];height=self.hi[k]-self.lo[k]
        u0=self.lo[j]+relative[0]*width;v0=self.lo[k]+relative[1]*height
        verts=[];faces=[];colors=[];uv=[];weights=[]
        # Clustered, irregular foliose lobes with pale margins. Each sheet
        # follows the actual carved wood relief and carries transferred weights.
        for l in range(12):
            du=(rng.random()-.5)*width*spread[0];dv=(rng.random()-.5)*height*spread[1]
            u=u0+du;v=v0+dv
            center=self.cast(u,v,axis)
            if center is None:continue
            r=scale*(.68+.85*rng.random());count=10+rng.randrange(4);theta=rng.random()*math.tau
            samples=[]
            for i in range(count):
                a=theta+i*math.tau/count;rr=r*(.60+.38*rng.random())*(1+.13*math.cos(a*3))
                hit=self.cast(u+rr*math.cos(a),v+rr*.76*math.sin(a),axis)
                if hit is None or (hit[0]-center[0]).length>r*2.9 or hit[1].dot(center[1])<.27:break
                samples.append(hit)
            if len(samples)!=count:continue
            b=len(verts)
            cp,cn,cw=center
            verts.append(cp+cn*r*.18);colors.append(srgb(pal[0]));weights.append(cw);uv.append((.5,.5))
            for i,(p,n,w) in enumerate(samples):
                a=theta+i*math.tau/count;fold=r*(.055+.055*(1+math.sin(a*3)))
                verts.append(p+n*fold);colors.append(srgb(pal[1+(i%3==0)]));weights.append(w);uv.append((.5+.48*math.cos(a),.5+.48*math.sin(a)))
            for i in range(count):faces.append((b,b+1+i,b+1+(i+1)%count))
            # Attached folded edge, not a floating decorative disc.
            for p,n,w in samples:
                verts.append(p+n*r*.012);colors.append(srgb(pal[0]));weights.append(w);uv.append((.5,.5))
            for i in range(count):
                a=b+1+i;c=b+1+(i+1)%count
                faces.append((a,c,c+count,a+count))
        if not faces:return None
        ob=sk.mesh('fitted foliose lichen '+tag,verts,faces,sk.MOSS(),weights,colors,uv,closed=False)
        ob['fitted_growth']=True
        return ob

# Chosen native locations are deliberately asymmetric, grouped at moisture
# traps and existing structural joints instead of globally scattering dots.
PATCHES={
 'root_sentinel':[
   ('sculpted shoulder layered slab L0',(.55,.65),(.46,.42),1,.033),
   ('sculpted shoulder layered slab L1',(.40,.68),(.43,.48),1,.029),
   ('irregular chest cuirass scute -1.2',(.46,.72),(.28,.26),1,.022),
   ('heavy forearm lamina R1',(.43,.46),(.32,.38),1,.024),
   ('knee sculpted bark protection R',(.50,.68),(.43,.35),1,.023)],
 'bramble_warden':[
   ('broad modeled scapula -1',(.46,.70),(.34,.34),2,.026),
   ('heavy rib bark armor 1.1',(.52,.56),(.31,.32),2,.027),
   ('haunch rough armor -1',(.50,.66),(.40,.33),2,.024),
   ('massive scute on wrist FL',(.50,.64),(.34,.30),1,.022)],
 'elder_grove':[
   ('heavy splintered shoulder shell L0',(.47,.57),(.38,.39),1,.046),
   ('ancient layered shoulder bark -1.3',(.52,.50),(.37,.35),1,.040),
   ('aged stone bound into wrist R',(.54,.53),(.32,.34),1,.040),
   ('living root buttress 4',(.53,.54),(.39,.32),2,.047),
   ('living root buttress 1',(.43,.50),(.36,.36),2,.040),
   ('elder sweeping cheek bone L',(.56,.58),(.22,.31),1,.023)]
}
PALETTES={'root_sentinel':('#425438','#829c51','#b2c487'),'bramble_warden':('#414337','#77794b','#b49b65'),'elder_grove':('#3a5a45','#849c73','#c0cdb2')}


def refine_expression(rig,parts):
    """Individual optic shapes and intentional asymmetric crown growth.
    All adjusted meshes remain on their authored facial/crown skin weights.
    """
    name=rig['creature']
    params={
       'root_sentinel':('sentinel narrowed amber eye',1.16,1.22,'#e4ce69','#292619'),
       'bramble_warden':('wardens slit amber eye',1.13,1.16,'#f29436','#241616'),
       'elder_grove':('elder narrow luminous eye',1.15,1.26,'#9fdfb6','#223c32')}
    prefix,sx,sz,iris,pupil=params[name]
    for side,sign in [('L',-1),('R',1)]:
        eyes=[o for o in parts if (' • '+prefix+' '+side+' • ') in o.name]
        assert len(eyes)>=5,(name,side,[o.name for o in eyes])
        cornea=next(p for p in eyes if p.name.endswith(' • cornea'))
        co=[v.co for v in cornea.data.vertices]
        center=sum(co,Vector())/len(co)
        angle=sign*.57 if name=='bramble_warden' else 0.
        tx=Vector((math.cos(angle),math.sin(angle),0));ny=Vector((-math.sin(angle),math.cos(angle),0))
        for p in eyes:
            is_pupil=p.name.endswith('optic pupil');is_iris=p.name.endswith('iris radially painted')
            attr=p.data.color_attributes.get('Pigment')
            for v in p.data.vertices:
                q=v.co-center
                wx=sx
                wz=sz
                if is_pupil:
                    # The Warden's narrow slit differs from the Sentinel's
                    # rounder watchful eye and the Elder's serene jade iris.
                    wx*=.54 if name=='bramble_warden' else .78
                    wz*=1.27 if name=='bramble_warden' else .98
                v.co=center+tx*q.dot(tx)*wx+ny*q.dot(ny)+Vector((0,0,q.z*wz))
                if attr and (is_pupil or is_iris):
                    old=tuple(attr.data[v.index].color[:3])
                    # Preserve radial iris painting, but tint it deliberately.
                    tint=srgb(pupil if is_pupil else iris)
                    rgb=mix(old,grade(tint,.65+.35*clamp(sum(old)/.40)),.81)
                    attr.data[v.index].color=(*rgb,1)
            p.data.update()
    for o in parts:
        label=o.name.lower()
        if name=='root_sentinel' and any(q in label for q in ['crown','antler','bough']):
            for v in o.data.vertices:
                x,y,z=v.co
                a=smooth((z-2.21)/.63)
                # The left fork grew in shade and bent outward; the right
                # remains a compact spear. The root attachment is unchanged.
                v.co.x=x+(-.12 if x<-.035 else .025)*a
                v.co.y=y+(.06 if x<-.035 else -.04)*a
            o.data.update()
        elif name=='elder_grove' and any(q in label for q in ['dense living canopy','crown','bough']):
            for v in o.data.vertices:
                x,y,z=v.co
                a=smooth((z-3.28)/.76)
                v.co.x=x+.045*a*math.sin(z*3+x)
                v.co.z=z-.065*a*smooth((x+.3)/1.3)
            o.data.update()
    print('GUARDIAN FACIAL FINISH',name,flush=True)

def finish_guardian(rig,parts):
    if rig.get('guardian_finish_version')==FINISH_VERSION:return False
    name=rig['creature'];assert name in PATCHES
    sk.PREFIX=name;sk.RIG=rig;sk.COL=rig.users_collection[0];sk.PARTS=parts
    for m in sk.bpy.data.materials:
        if m.use_nodes:sk.MATS.setdefault(m.name,m)
    paint_finish(rig,list(parts))
    refine_expression(rig,list(parts))
    rng=random.Random(864+len(name));growth=[]
    for tag,(label,rel,spread,axis,scale) in enumerate(PATCHES[name]):
        ob=next((p for p in parts if p.name.endswith(' • '+label)),None)
        if not ob:
            print('MISSING FIT SURFACE',name,label,flush=True);continue
        new=NativeSurface(ob).patch(str(tag),rel,spread,axis,scale,PALETTES[name],rng)
        if new:growth.append(new)
    assert len(growth)>=3,(name,len(growth))
    for ob in growth:
        for v in ob.data.vertices:
            assert abs(sum(g.weight for g in v.groups)-1)<1e-4,(ob.name,v.index)
    rig['guardian_finish_version']=FINISH_VERSION
    print('GUARDIAN FINISH',name,len(growth),sum(len(o.data.vertices) for o in growth),flush=True)
    return True
