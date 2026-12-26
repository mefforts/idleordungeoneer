"""Native tailoring refinement: true weighted embroidered relief and fitted helmet silhouettes.

Each thread vertex is sampled from the existing cloak's actual UV surface
and inherits its bilinearly interpolated cloth-control weights, so embroidery
deforms with all existing fabric simulations and locomotion animations.
No material decals, floating imagery, rig changes or new equipment slots.
"""
import os,sys,bisect
sys.path.insert(0,os.path.dirname(__file__))
from core import *
rest()

class ClothSampler:
    def __init__(self,ob):
        self.ob=ob;self.vertices={};uv=ob.data.uv_layers.active
        assert uv is not None
        for loop in ob.data.loops:
            v=ob.data.vertices[loop.vertex_index];key=tuple(round(c,6) for c in uv.data[loop.index].uv)
            if key not in self.vertices or v.co.y>self.vertices[key].co.y:self.vertices[key]=v
        self.us=sorted(set(u for u,v in self.vertices));self.vs=sorted(set(v for u,v in self.vertices))
        assert len(self.us)*len(self.vs)==len(self.vertices),(ob.name,len(self.us),len(self.vs),len(self.vertices))
        self.names={g.index:g.name for g in ob.vertex_groups}
    def lookup(self,u,v):
        u=max(self.us[0],min(self.us[-1],u));v=max(self.vs[0],min(self.vs[-1],v))
        i=max(0,min(len(self.us)-2,bisect.bisect_right(self.us,u)-1));j=max(0,min(len(self.vs)-2,bisect.bisect_right(self.vs,v)-1))
        a=(u-self.us[i])/(self.us[i+1]-self.us[i]);b=(v-self.vs[j])/(self.vs[j+1]-self.vs[j])
        p=Vector();weights={}
        for x,y,f in [(i,j,(1-a)*(1-b)),(i+1,j,a*(1-b)),(i,j+1,(1-a)*b),(i+1,j+1,a*b)]:
            vertex=self.vertices[(self.us[x],self.vs[y])];p+=vertex.co*f
            for g in vertex.groups:
                name=self.names[g.group];weights[name]=weights.get(name,0)+g.weight*f
        # The GLB has at most four cloth controls in each original grid patch.
        # Keep the same four strongest at shared cell boundaries, renormalized.
        strongest=sorted(weights.items(),key=lambda q:q[1],reverse=True)[:4]
        total=sum(w for _,w in strongest);weights={n:w/total for n,w in strongest if w>1e-7}
        return p,weights
    def point(self,u,v):
        p,w=self.lookup(u,v);a=self.lookup(u+.002,v)[0]-self.lookup(u-.002,v)[0];b=self.lookup(u,v+.002)[0]-self.lookup(u,v-.002)[0]
        n=a.cross(b).normalized()
        if n.y<0:n=-n
        return p,w,n

gold=mat('Oathbound • old honey satin embroidery',(.48,.255,.061),.76,.09)
shadow=mat('Oathbound • oxblood satin embroidery',(.20,.031,.042),.78,.0)
flax=mat('Wayfarer • antique flax embroidered thread',(.30,.215,.101),.83,.0)
silver=mat('Riftwarden • moonlit silver woven thread',(.49,.56,.64),.73,.12)
violet=mat('Riftwarden • muted lavender woven thread',(.24,.29,.43),.80,.04)

def thread(sampler,name,coords,kit,material,width=.0024,height=.00115):
    points=[Vector((u,v)) for u,v in coords]
    length=sum((a-b).length for a,b in zip(points,points[1:]));steps=max(8,int(length*100))
    verts=[];weights=[];faces=[];uv=[];K=8
    for i in range(steps+1):
        t=i/steps;uv0=hermite(points,t);tangent=hermite(points,min(1,t+.002))-hermite(points,max(0,t-.002))
        # Convert across-thread distance in physical cloth space, not UV units.
        tangent=Vector((tangent.x*.45,tangent.y*1.0))
        if tangent.length<1e-7:tangent=Vector((1,0))
        tangent.normalize();side=Vector((-tangent.y/.45,tangent.x))
        for j in range(K):
            a=2*pi*j/K;uvp=uv0+side*(width*cos(a))
            p,w,n=sampler.point(*uvp)
            p+=n*(height*(1.18+.78*sin(a)))
            verts.append(tuple(p));weights.append(w);uv.append((j/K,t))
    for i in range(steps):
        for j in range(K):
            a=i*K+j;b=i*K+(j+1)%K;faces.append((a,b,b+K,a+K))
    faces.extend([tuple(reversed(range(K))),tuple(steps*K+j for j in range(K))])
    return mesh(name,verts,faces,material,kit,'cloak',weights,uv,closed=True)

def arc(cx,cy,rx,ry,a,b,n=18):
    return [(cx+rx*cos(mix(a,b,i/n)),cy+ry*sin(mix(a,b,i/n))) for i in range(n+1)]
def make(kit):
    ob=next(o for o in bpy.data.objects if o.type=='MESH' and o.get('asset_set')==kit and o.get('equip_slot')=='cloak' and o.name.startswith(kit+' cloak • double-sided'))
    sample=ClothSampler(ob)
    def draw(name,coords,m,w=.0024,h=.00115):return thread(sample,kit+' cape • '+name,coords,kit,m,w,h)
    if kit=='oathbound':
        # Open heraldic shield, broken sun and narrow spearlike star.
        outer=[(.50,.85),(.68,.80),(.78,.68),(.74,.49),(.64,.39),(.50,.32),(.36,.39),(.26,.49),(.22,.68),(.32,.80),(.50,.85)]
        draw('couched heraldic shield',outer,gold,.0040,.0015)
        inner=[(.50,.81),(.66,.76),(.73,.67),(.69,.51),(.60,.42),(.50,.36),(.40,.42),(.31,.51),(.27,.67),(.34,.76),(.50,.81)]
        draw('inner oxblood relief',inner,shadow,.0025)
        for s in (-1,1):
            a0,a1=(.19,pi-.19) if s==1 else (pi+.19,2*pi-.19)
            draw('broken sun arc '+str(s),arc(.50,.605,.112,.086,a0,a1),gold,.0038)
            draw('laurel stem '+str(s),[(.50+s*.04,.46),(.50+s*.105,.49),(.50+s*.17,.57),(.50+s*.17,.65),(.50+s*.11,.72)],gold,.0024)
            for i in range(3):
                u=.50+s*(.10+.022*i);v=.51+.057*i
                draw('laurel stitch '+str(s)+'.'+str(i),[(u,v),(u+s*.035,v+.012),(u+s*.024,v+.039)],gold,.0021)
        draw('fractured oath spear',[(.50,.41),(.50,.58),(.486,.62),(.50,.775),(.514,.62),(.50,.58)],gold,.0037)
        color=gold
    elif kit=='riftwarden':
        draw('astral circular binding',arc(.50,.615,.235,.200,0,2*pi,36),silver,.0032)
        draw('inner moon crescent outer',arc(.51,.63,.145,.135,.31,2*pi-.69,24),silver,.0036)
        draw('inner moon crescent inner',arc(.557,.645,.105,.113,2*pi-.69,.31,24),silver,.0031)
        draw('vertical shard',[(.50,.47),(.535,.575),(.50,.77),(.465,.575),(.50,.47)],violet,.0035)
        for j,(u,v) in enumerate([(.327,.74),(.695,.70),(.68,.50),(.32,.48),(.50,.40)]):
            draw('stitched star '+str(j),[(u-.013,v),(u,v+.022),(u+.013,v),(u,v-.022),(u-.013,v)],silver,.0021)
        for j,(a,b) in enumerate([((.327,.74),(.695,.70)),((.695,.70),(.68,.50)),((.68,.50),(.50,.40)),((.50,.40),(.32,.48))]):
            draw('constellation silk seam '+str(j),[a,b],violet,.0015)
        color=silver
    else:
        draw('forester stem',[(.40,.31),(.46,.42),(.48,.54),(.54,.66),(.56,.80)],flax,.0030)
        for j,(u,v,sign) in enumerate([(.46,.42,-1),(.48,.54,1),(.51,.61,-1),(.54,.69,1),(.56,.77,-1)]):
            draw('botanical branch '+str(j),[(u,v),(u+sign*.115,v+.034),(u+sign*.161,v+.078),(u+sign*.100,v+.063),(u,v)],flax,.0024)
        color=flax
    # Deliberately spaced continuous welt and herringbone stitches above hem.
    draw('reinforced hem braid',[(.11,.12),(.28,.126),(.50,.12),(.72,.126),(.89,.12)],color,.0028)
    for j in range(13):
        u=.14+j*.72/12
        draw('hem herringbone stitch '+str(j),[(u-.012,.095),(u,.111),(u+.012,.095)],color,.00165)
for kit in ('wayfarer','oathbound','riftwarden'):make(kit)

# Fitted fringe is original hero hair, duplicated only into modular helmets
# so the same character remains recognizable with any equipped headgear.
hair_parts=['fitted inner swept fringe','fitted silvery forelock','fitted swept dominant','fitted left temple','fitted right temple']
originals=[o for o in bpy.data.objects if o.type=='MESH' and o.get('asset_set')=='wayfarer' and o.get('equip_slot')=='headgear' and any(k in o.name for k in hair_parts)]
for kit in ('oathbound','riftwarden'):
    for old in originals:
        o=old.copy();o.data=old.data.copy();C.objects.link(o);o.name=kit+' helm • '+old.name.split(' • ')[-1];o['asset_set']=kit;o['set']=kit;o['equip_slot']='headgear';o['slot']='headgear'
        for v in o.data.vertices:
            # Keep the hair beneath the armored brow and close to cheek.
            z=v.co.z
            v.co.y+=.004+.006*smooth((z-1.71)/.08)
            v.co.x*=.96
        o.data.update()
    for o in bpy.data.objects:
        if o.type!='MESH' or o.get('asset_set')!=kit or o.get('equip_slot')!='headgear' or any(h in o.name for h in hair_parts):continue
        is_fin=' fin' in o.name.lower() or 'glyph' in o.name.lower()
        for v in o.data.vertices:
            x,y,z=v.co;top=smooth((z-1.715)/.125)
            if kit=='oathbound':
                # Taper the forged crown and carry the top crest into an
                # angular longitudinal ridge. All existing fittings map together.
                v.co.x*=1-.13*top
                v.co.z+=.027*top*gauss(x,0,.071)
                v.co.y+=.012*top
            else:
                # Swept-back soulsteel crown, longer and more elegant profile.
                v.co.x*=1-.07*top
                v.co.z+=.034*top*gauss(x,0,.09)
                v.co.y+=.019*top
                if is_fin:
                    sweep=smooth((z-1.72)/.13)
                    v.co.y+=.024*sweep;v.co.z+=.019*sweep
        o.data.update()
scene['cloth_embroidery']='Closed raised satin thread shells, actual cape UV surface, four normalized original cloth controls per vertex.'
rig.animation_data.action=bpy.data.actions['Idle • drawn weapon'];scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
