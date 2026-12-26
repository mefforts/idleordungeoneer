"""Native art finish for the existing twelve organic and sepulchral creatures.
All bind geometry, original armatures/actions, UVs and vertex weights survive.
Masks receive surface-fitted metal inlay; cloth thread follows its actual skin.
"""
import bpy,sys,math,random
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
from math import sin,cos,pi,exp,sqrt
sys.path.insert(0,str(Path(__file__).parent))
import sculpt_kit as sk
scene=bpy.context.scene
out=Path(sys.argv[sys.argv.index('--')+1])
rigs=[o for o in bpy.data.objects if o.type=='ARMATURE' and 'creature' in o]
assert len(rigs)==6
def clamp(v,a=0,b=1):return max(a,min(b,v))
def ss(a,b,v):
    t=clamp((v-a)/(b-a));return t*t*(3-2*t)
def g(x,c,w):return exp(-((x-c)/w)**2)
def color(c,f,tint=(1,1,1),mix=None):
    x=[clamp(c[i]*f*tint[i]) for i in range(3)]
    if mix:
        ref,a=mix;x=[clamp(x[i]*(1-a)+ref[i]*a) for i in range(3)]
    return (*x,c[3])
def uv_for(o):
    if not o.data.uv_layers:return {}
    lay=o.data.uv_layers.active;d={}
    for loop in o.data.loops:
        q=lay.data[loop.index].uv
        d.setdefault(loop.vertex_index,(float(q.x)%1.000001,float(q.y)))
    return d
def bounds(o):
    p=[v.co for v in o.data.vertices]
    lo=Vector(tuple(min(v[i] for v in p) for i in range(3)));hi=Vector(tuple(max(v[i] for v in p) for i in range(3)))
    return lo,hi
def norm(p,lo,hi):return [(p[i]-lo[i])/max(1e-6,hi[i]-lo[i]) for i in range(3)]
def skin_weights(o,i,rig):
    p=o.data.vertices[i];prefix=rig['creature']+'_'
    w={o.vertex_groups[x.group].name.removeprefix(prefix):x.weight for x in p.groups if x.weight>.0001}
    return w or {'head':1.}
def weighted_mix(a,b,t):
    return {k:a.get(k,0)*(1-t)+b.get(k,0)*t for k in a.keys()|b.keys()}
def tube(name,pts,weights,mat,pigment,radius,face=False):
    # Low sided, capped, raised metal/thread; no detached decoration sprites.
    if len(pts)<2:return None
    verts=[];colors=[];uv=[];ws=[];faces=[];n=7
    for i,p in enumerate(pts):
        v=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)])
        if v.length<.00001:return None
        v.normalize();norm=Vector((0,-1,0))
        norm-=v*norm.dot(v)
        if norm.length<.08:norm=Vector((0,0,1))-v*v.z
        norm.normalize();side=v.cross(norm).normalized()
        r=radius*(.65 if i in (0,len(pts)-1) else 1)
        for k in range(n):
            a=2*pi*k/n
            verts.append(tuple(p+r*(side*cos(a)+norm*sin(a))));colors.append(sk.grade(pigment,.85+.18*sin(a)));ws.append(weights[i]);uv.append((k/n,i/max(1,len(pts)-1)))
    for i in range(len(pts)-1):
        for k in range(n):
            a=i*n+k;b=i*n+(k+1)%n;faces.append((a,b,b+n,a+n))
    faces.extend([tuple(reversed(range(n))),tuple((len(pts)-1)*n+i for i in range(n))])
    ob=sk.mesh(name,verts,faces,mat,ws,colors,uv,closed=True)
    ob['fitted_finish']=True
    if face:ob['detail_face']=True
    return ob

def forest(rig,parts):
    k=rig['creature'];changed=0
    for o in parts:
        if not o.data.vertices or not o.data.materials:continue
        n=o.name.lower();mat=o.data.materials[0].name.lower();pig=o.data.color_attributes.get('Pigment')
        if not pig:continue
        lo,hi=bounds(o);uvo=uv_for(o)
        for v in o.data.vertices:
            x,y,z=v.co;u,t,w=norm(v.co,lo,hi);c=pig.data[v.index].color
            f=1.;tint=(1,1,1);mx=None
            if k=='bramble_hound':
                if any(q in n for q in ('wolf skull','lower muzzle','canine nose','nostril','snarl crease','upper fang')):
                    v.co.y-=.047*ss(.69,1.0,-y)
                    v.co.x*=1-.095*ss(.68,1.0,-y)
                if 'golden hound eye' in n:
                    s=1 if x>0 else -1
                    v.co.z=.778+(z-.778)*.73+.12*(abs(x)-.111)
                    v.co.y+=.004*g(abs(x),.111,.055)
                    if 'iris' in n:tint=(1,.79,.61)
                if 'severe angular orbital ridge' in n:
                    v.co.z-=.019*g(abs(x),.074,.057);v.co.y-=.006
                if 'wood' in mat:
                    f=.80+.16*ss(.25,.76,z)
                    tint=(.97,1.02,1.05)
                    if any(q in n for q in ('skull','cheek','ridge','muzzle')):
                        f*=1-.38*g(abs(x),.11,.077)*g(z,.777,.048)
                        mx=(sk.srgb('#d2a16c'),.14*g(abs(x),.04,.07)*g(z,.66,.05))
                    if 'bramble spine' in n:f*=.68+.34*ss(.25,.98,w);tint=(1.12,.88,.66)
                    if 'rib scute' in n:mx=(sk.srgb('#6b7550'),.13+.23*ss(.42,.94,w))
                if 'moss and leaves' in mat:tint=(.79,1.19,.78);f=.80+.27*w
            elif k=='moss_beetle':
                if any(q in n for q in ('elytron','laminated chitin shield','armored stag head','leg dorsal shield','cheek plate','tibia blade')):
                    # Dark bronzed emerald beetle, not another brown spider.
                    mx=(sk.srgb('#456d48'),.45+.24*ss(.35,.90,w));f=.70+.30*w
                    if 'elytron edge' in n:mx=(sk.srgb('#a19052'),.48);f=.85
                if 'mandible' in n or 'inner tooth' in n:
                    mx=(sk.srgb('#8a6535'),.40*(1-ss(.18,.83,w)));f=.88+.12*w
                if 'moss and leaves' in mat:tint=(.82,1.16,.77)
            elif k=='root_crawler':
                if 'wood' in mat or 'cuticle' in mat:
                    # Dark red subterranean heartwood, grey armor edges.
                    f=.68+.26*w;tint=(1.21,.84,.75)
                    if 'carapace' in n or 'spine shield' in n:
                        mx=(sk.srgb('#49383e'),.30+.15*(1-w))
                    if 'claw' in n or 'pointed' in n:mx=(sk.srgb('#a97345'),.28*w)
                if 'iris' in n:tint=(1.15,.72,.49)
            elif k=='walking_sapling':
                if 'wood' in mat:
                    f=.86+.21*w;tint=(1.04,.90,.77)
                    if any(q in n for q in ('trunk flake','rib','bark shell','forearm overlapping','root claw')):
                        mx=(sk.srgb('#b2976c'),.25*g(w,.86,.28))
                    if 'face' in n or 'nose' in n or 'cheek plane' in n:
                        mx=(sk.srgb('#d8bc86'),.22*g(abs(x),.055,.12)*g(z,1.03,.24))
                if 'russet maple' in n:
                    f=.85+.25*w;tint=(1.17,.73+.30*w,.53+.29*w)
            elif k=='capling':
                if 'mushroom cap' in mat:
                    # Hand-painted warm crown and cool wine underside; leave pale flecks.
                    f=.73+.27*ss(.15,.90,w);tint=(1.13,.78+.25*w,.93)
                if 'soft mask stem face' in n:
                    # Gentle cheek warmth, not humanoid makeup.
                    mx=(sk.srgb('#bb7354'),.20*g(abs(x),.135,.058)*g(w,.42,.23));f=.90+.10*w
            elif k=='mossling':
                if 'wood' in mat:
                    f=.77+.27*w;tint=(.91,1.03,.87)
                    if 'face mask' in n or 'nose bridge' in n:
                        mx=(sk.srgb('#bda46d'),.17*g(w,.57,.32))
                if 'moss and leaves' in mat:
                    f=.79+.30*w;tint=(.85,1.12,.78)
            pig.data[v.index].color=color(c,f,tint,mx)
        o.data.update();changed+=1
    return changed

def finish_mask(rig,mask,bronze):
    k=rig['creature'];headz=(1.08 if k=='shroudling' else 1.66)*.77
    v=[p.co.copy() for p in mask.data.vertices];mask.data.calc_loop_triangles()
    tree=BVHTree.FromPolygons(v,[tuple(p.vertices) for p in mask.data.loop_triangles],all_triangles=True)
    if k=='shade':
        # A split-point funerary seal and long cheek lines, each on the mask
        # itself, away from both genuine eye apertures.
        paths=[[(0,.165),(-.031,.118),(0,.083),(.031,.118),(0,.165)],
               [(-.010,.152),(0,.133),(.010,.152)],
               [(-.130,.012),(-.102,-.046),(-.063,-.109),(-.032,-.160)],
               [(.130,.012),(.103,-.047),(.067,-.107),(.032,-.160)],
               [(-.036,-.123),(0,-.151),(.036,-.123)]]
        pigment='#ad8e5a';radius=.0048
    else:
        # Childlike rounded crescent and cheek whiskers distinguish the little spirit.
        paths=[[(-.056,.145),(-.030,.121),(0,.114),(.030,.121),(.056,.145)],
               [(-.024,.163),(0,.178),(.024,.163)],
               [(-.160,-.052),(-.139,-.080),(-.088,-.111)],
               [(.160,-.052),(.139,-.080),(.088,-.111)],
               [(-.029,-.083),(0,-.095),(.029,-.083)]]
        pigment='#99724b';radius=.0040
    count=0
    for j,path in enumerate(paths):
        pts=[]
        for i in range(len(path)-1):
            for a in range(7):
                t=a/7;px=path[i][0]*(1-t)+path[i+1][0]*t;pz=path[i][1]*(1-t)+path[i+1][1]*t
                hit,n,ix,_=tree.ray_cast(Vector((px,-2,headz+pz)),Vector((0,1,0)))
                if hit is None:continue
                if n.y>0:n=-n
                pts.append(hit+n*.0025)
        px,pz=path[-1];hit,n,ix,_=tree.ray_cast(Vector((px,-2,headz+pz)),Vector((0,1,0)))
        if hit is not None:
            if n.y>0:n=-n
            pts.append(hit+n*.0025)
        # Do not bridge an unsupported stretch or eye opening.
        if len(pts)<5 or any((b-a).length>.035 for a,b in zip(pts,pts[1:])):continue
        ob=tube('surface fitted funerary mask inlay '+str(j),pts,[{'head':1} for p in pts],bronze,pigment,radius,True)
        if ob:count+=1
    assert count>=3,(rig.name,count)
    return count

def cloth_thread(rig,o,thread):
    # Select existing UV edge points on the true thick drape, retaining exact
    # vertex weights at both ends of every stitched dash. No sleeve simulation
    # or detached static trim is introduced.
    uv=uv_for(o)
    if not uv:return 0
    count=0
    for side in (.105,.895):
        for j in range(10):
            t=.12+j*.072;chosen=[]
            for off in (-.022,.022):
                target=t+off
                ids=sorted(uv,key=lambda i:(uv[i][0]-side)**2+(uv[i][1]-target)**2)[:8]
                if not ids:continue
                best=min(ids,key=lambda i:(uv[i][0]-side)**2+(uv[i][1]-target)**2+.004*max(0,o.data.vertices[i].normal.y))
                if abs(uv[best][0]-side)>.08 or abs(uv[best][1]-target)>.07:continue
                v=o.data.vertices[best];n=v.normal.normalized()
                if n.y>0:n=-n
                chosen.append((v.co+n*.0022,skin_weights(o,best,rig)))
            if len(chosen)!=2:continue
            (p,a),(q,b)=chosen
            if not .004<(q-p).length<.12:continue
            ob=tube('tailored shroud stitch '+str(side)+' '+str(j),[p,p.lerp(q,.5),q],[a,weighted_mix(a,b,.5),b],thread,'#aa9370' if rig['creature']=='shade' else '#bba17d',.0019)
            if ob:count+=1
    return count

def surface_sampler(o,rig,axis):
    """Sample true bind triangles with barycentric skin weight transfer."""
    v=[q.co.copy() for q in o.data.vertices];o.data.calc_loop_triangles()
    triangles=[tuple(p.vertices) for p in o.data.loop_triangles]
    tree=BVHTree.FromPolygons(v,triangles,all_triangles=True);lo,hi=bounds(o)
    def cast(u,t,offset=0.):
        if axis=='front':
            p=Vector((lo.x+(hi.x-lo.x)*u,lo.y-2,lo.z+(hi.z-lo.z)*t));direction=Vector((0,1,0))
        else:
            p=Vector((lo.x+(hi.x-lo.x)*u,lo.y+(hi.y-lo.y)*t,hi.z+2));direction=Vector((0,0,-1))
        q,n,ix,d=tree.ray_cast(p,direction)
        if q is None:return None
        if n.dot(direction)>0:n=-n
        a,b,c=triangles[ix];A,B,C=v[a],v[b],v[c];ab=B-A;ac=C-A;ap=q-A
        x=ab.dot(ab);y=ab.dot(ac);z=ac.dot(ac);den=x*z-y*y
        if abs(den)<1e-12:return None
        beta=clamp((z*ab.dot(ap)-y*ac.dot(ap))/den);gamma=clamp((x*ac.dot(ap)-y*ab.dot(ap))/den)
        weights=defaultdict(float)
        for i,w in zip((a,b,c),(max(0,1-beta-gamma),beta,gamma)):
            for k,val in skin_weights(o,i,rig).items():weights[k]+=w*val
        weights=dict(sorted(weights.items(),key=lambda x:x[1],reverse=True)[:4]);total=sum(weights.values())
        if total<.00001:return None
        return q+n*offset,{k:w/total for k,w in weights.items()}
    return cast
def reliquary_plate(rig,o,bronze):
    """A shattered, retained burial-armor fragment on the actual mantle."""
    cast=surface_sampler(o,rig,'front')
    # Asymmetric broken lower edge; the original ribs and arm joints remain open.
    outline=[(-.28,.04),(-.21,.18),(.06,.23),(.26,.10),(.25,-.13),(.07,-.19),(-.03,-.10),(-.19,-.24),(-.29,-.10)]
    found=None
    for center in [(u,v) for u in (.48,.58,.38,.68,.28) for v in (.82,.73,.88,.65)]:
        for scale in (1.0,.84,.68,.52,.38):
            if all(cast(center[0]+a*scale*f,center[1]+b*scale*f,.009) for a,b in outline for f in (.05,.35,.65,1)):
                score=scale+.13*center[1]-.10*abs(center[0]-.5)
                if found is None or score>found[0]:found=(score,center,scale)
                break
    if not found:raise RuntimeError('No supported armor fragment on '+o.name)
    _,center,scale=found;n=len(outline);rings=5;vs=[];ws=[];uv=[];cs=[];fs=[]
    for layer in (0,1):
        for j in range(rings+1):
            f=.02+.98*j/rings
            for i,(a,b) in enumerate(outline):
                u=center[0]+a*scale*f;t=center[1]+b*scale*f
                off=.007 if layer else .013+.013*(1-f)
                q,w=cast(u,t,off);vs.append(tuple(q));ws.append(w);uv.append((u,t))
                c=sk.mix('#433b38','#a1865d',.31+.49*ss(.68,.98,f)+.06*sin(i*2.1))
                cs.append(c)
    stride=(rings+1)*n
    for layer in (0,1):
        for j in range(rings):
            for i in range(n):
                a=layer*stride+j*n+i;b=layer*stride+j*n+(i+1)%n
                f=(a,b,b+n,a+n);fs.append(f if layer==0 else f[::-1])
        fs.append(tuple(layer*stride+i for i in range(n)))
    for i in range(n):
        a=rings*n+i;b=rings*n+(i+1)%n;fs.append((a,b,b+stride,a+stride))
    plate=sk.mesh('broken funerary mantle plate',vs,fs,bronze,ws,cs,uv,closed=True);plate['fitted_finish']=True
    # Fine incised ridges, raised about half the plate thickness, follow
    # the same mantle skin rather than floating rigidly beside it.
    for j,path in enumerate([[(-.14,.09),(0,.14),(.14,.05)],[(-.16,.015),(-.06,-.06),(.04,.025),(.13,-.04)]]):
        ps=[];w=[]
        for i in range(len(path)-1):
            for k in range(8):
                x=k/8;u=center[0]+scale*(path[i][0]*(1-x)+path[i+1][0]*x);t=center[1]+scale*(path[i][1]*(1-x)+path[i+1][1]*x)
                hit=cast(u,t,.027)
                if hit:ps.append(hit[0]);w.append(hit[1])
        if len(ps)>5:tube('broken plate chased line '+str(j),ps,w,bronze,'#aa9068',.003)
    print('FITTED BURIAL ARMOR',rig.name,center,scale,flush=True);return 1
def scarab_inlay(rig,o,bronze):
    cast=surface_sampler(o,rig,'top')
    # Distinct W-shaped chiselled ribs and a broken longitudinal line; placed
    # separately on both native elytra rather than a stamped mirrored decal.
    left=o.name.endswith(' L')
    paths=[[(.22,.22),(.34,.32),(.44,.27),(.53,.40),(.65,.34),(.72,.47)],
           [(.40,.49),(.47,.59),(.42,.69),(.54,.81)]]
    if not left:paths=[[(1-a,b+.04*sin(i)) for i,(a,b) in enumerate(p)] for p in paths]
    count=0
    for j,path in enumerate(paths):
        ps=[];weights=[]
        for i in range(len(path)-1):
            for k in range(8):
                x=k/8;hit=cast(path[i][0]*(1-x)+path[i+1][0]*x,path[i][1]*(1-x)+path[i+1][1]*x,.004)
                if hit:ps.append(hit[0]);weights.append(hit[1])
        if len(ps)<8 or any((b-a).length>.08 for a,b in zip(ps,ps[1:])):continue
        if tube('burial insect surface relief '+str(j),ps,weights,bronze,'#817050',.007):count+=1
    return count
def crypt(rig,parts):
    k=rig['creature'];changed=0
    bronze=bpy.data.materials.get('Sepulchral • hand burnished bronze');assert bronze
    thread=bpy.data.materials.get('Sepulchral • woven aged gold thread')
    if thread is None:thread=sk.material('Sepulchral • woven aged gold thread',.84,.05)
    add=0
    for o in parts:
        if not o.data.vertices or not o.data.materials:continue
        n=o.name.lower();mat=o.data.materials[0].name.lower();pig=o.data.color_attributes.get('Pigment')
        if not pig:continue
        lo,hi=bounds(o);uvo=uv_for(o)
        for v in o.data.vertices:
            x,y,z=v.co;u,t,w=norm(v.co,lo,hi);a,b=uvo.get(v.index,(u,w));c=pig.data[v.index].color
            f=1.;tint=(1,1,1);mx=None
            if 'ancient ivory' in mat:
                # Age follows bone forms: a shaded epiphyseal edge, ochre
                # mineral staining and asymmetrical deposits, not uniform AO.
                axis=max(range(3),key=lambda i:hi[i]-lo[i]);q=(u,t,w)[axis]
                end=g(q,.05,.20)+g(q,.95,.17)
                f=.75+.24*(1-clamp(end))+.07*sin(8*u+3*t+1.3*w)
                tint=(1.00,.94,.82)
                mx=(sk.srgb('#7b6751'),.13+.12*g(u,.23,.23)*g(w,.32,.23))
                if 'cranium' in n:
                    f=.82+.20*ss(.28,.90,w);mx=(sk.srgb('#756150'),.15+.15*g(u,.65,.20)*g(w,.35,.18))
                    # Irregular fracture on one side of the frontal plate.
                    scar=g(u,.62+.07*sin(w*15),.020)*g(w,.72,.30)*g(t,.22,.33)
                    f*=1-.45*scar
                if k=='bone_scarab':
                    if 'elytron' in n or 'pronotum' in n:
                        f=.61+.37*ss(.25,.86,w);mx=(sk.srgb('#897451'),.25*(1-w)+.10)
                    if 'growth band' in n or 'carved bronze' in n:mx=(sk.srgb('#90683d'),.46);f=.82
                if k=='grave_crawler' and any(t in n for t in ('crest','orbital','angular skull','elongated frontal')):
                    mx=(sk.srgb('#887473'),.29);f=.67+.30*w
                if 'death mask' in n:
                    # Keep expressive aperture high contrast, warm lower edge.
                    f=.83+.18*ss(.15,.95,w);mx=(sk.srgb('#aa8d70'),.14*g(w,.20,.28))
                    if k=='shade':
                        f*=1-.24*g(u,.20+.05*sin(w*12),.036)*g(w,.52,.40)
                    else:mx=(sk.srgb('#aa8260'),.13+.15*g(w,.30,.19))
            if 'funerary woven shroud' in mat:
                hem=max(g(a,.085,.055),g(a,.915,.055));border=max(g(a,.15,.022),g(a,.85,.022))
                if k=='shade':tint=(.70,.80,1.18);f=.76+.24*w
                elif k=='shroudling':tint=(1.16,.87,.99);f=.85+.21*w
                else:tint=(.98,.74,.89);f=.82+.18*w
                if any(q in n for q in ('hood','cowl','panel','shroud','sleeve tail')):
                    mx=(sk.srgb('#a39273'),.35*hem+.19*border)
                    if 'rolled edge' in n:mx=(sk.srgb('#a08b6b'),.46)
                    if 'panel' in n or 'sleeve tail' in n:f*=1-.28*ss(.62,.95,b)
            if k=='grave_moth':
                if 'veined wing' in n:
                    # Original eye-spot shapes are reinforced by a soot rim,
                    # dusty ochre bars and blue-violet inner wing pigmentation.
                    edge=max(g(a,.06,.060),g(a,.94,.055),g(b,.92,.10))
                    spot=sqrt(((a-.66)/.17)**2+((b-.64)/.14)**2)
                    band=g(spot,1,.20);center=exp(-spot*spot*2.1)
                    f=.79+.19*b;tint=(.92,.93,1.13)
                    mx=(sk.srgb('#322c47'),clamp(.53*edge+.37*band+.30*center))
                if 'wing vein' in n:mx=(sk.srgb('#ac8e6c'),.34)
                if 'ruff' in n or 'thorax' in n:mx=(sk.srgb('#837486'),.22)
            if 'small soul light' in mat:
                if k=='shade':tint=(.69,1.16,1.14)
                if k=='grave_crawler':tint=(.83,.63,1.22)
                if k in ('shroudling','bone_scarab'):tint=(1.07,.82,.53)
            pig.data[v.index].color=color(c,f,tint,mx)
        o.data.update();changed+=1
        if n.endswith('individually carved ivory death mask'):add+=finish_mask(rig,o,bronze)
        if k=='bone_thrall' and 'over-the-shoulder funeral mantle' in n:add+=reliquary_plate(rig,o,bronze)
        if k=='bone_scarab' and 'divided bony elytron' in n:add+=scarab_inlay(rig,o,bronze)
        if (k=='shade' and ('free hanging torn shroud panel 0' in n or 'free hanging torn shroud panel 1' in n)) or (k=='shroudling' and 'free hanging torn shroud panel 0' in n):
            add+=cloth_thread(rig,o,thread)
    if k in ('shade','shroudling'):assert add>=5,(rig.name,add)
    if k in ('bone_thrall','bone_scarab'):assert add>=1,(rig.name,add)
    return changed,add

for rig in rigs:
    key=rig['creature'];assert not rig.get('regular_finish_v1')
    for track in rig.animation_data.nla_tracks:track.mute=True
    rig.animation_data.action=None
    for p in rig.pose.bones:p.matrix_basis.identity()
    sk.RIG=rig;sk.COL=rig.users_collection[0];sk.PREFIX=key;sk.PARTS=[]
    parts=[o for o in rig.children_recursive if o.type=='MESH']
    result=forest(rig,parts) if 'bramble_hound' in {r['creature'] for r in rigs} else crypt(rig,parts)
    rig['regular_finish_v1']=True
    print('NATIVE CREATURE FINISH',key,result,flush=True)
    # Check actual three named clips and finite animation of both original
    # geometry and surface-fitted details. Keep all original actions intact.
    clips=sorted((a for a in bpy.data.actions if a.name.startswith(key+' • ')),key=lambda a:a.name)
    assert len(clips)==3,(key,len(clips))
    chosen=[o for o in rig.children_recursive if o.type=='MESH' and o.get('fitted_finish')]
    if not chosen:chosen=sorted(parts,key=lambda p:len(p.data.vertices),reverse=True)[:4]
    sig=set()
    for action in clips:
        rig.animation_data.action=action
        if hasattr(action,'slots') and len(action.slots):rig.animation_data.action_slot=action.slots[0]
        scene.frame_set(round(action.frame_range[0]+.57*(action.frame_range[1]-action.frame_range[0])))
        deps=bpy.context.evaluated_depsgraph_get();deps.update()
        now=[]
        for p in chosen:
            e=p.evaluated_get(deps)
            assert len(e.data.vertices)==len(p.data.vertices)
            xyz=tuple(round(t,5) for t in e.data.vertices[len(e.data.vertices)//2].co)
            assert all(math.isfinite(t) for t in xyz);now.append(xyz)
        sig.add(tuple(now))
        print('NATIVE CREATURE ACTION',key,action.name,len(chosen),flush=True)
    assert len(sig)>=2,(key,len(sig))
    rig.animation_data.action=None
    for p in rig.pose.bones:p.matrix_basis.identity()
scene.frame_set(0)
for image in bpy.data.images:
    if image.source=='FILE':
        if not image.packed_file:image.pack()
        image.filepath='//materials/'+Path(image.filepath).name
for txt in list(bpy.data.texts):bpy.data.texts.remove(txt)
out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
