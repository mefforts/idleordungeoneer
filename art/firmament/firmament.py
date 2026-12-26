"""Original Fractured Firmament landmark master for Idle or Dungeoneer."""
import bpy,math,sys,random
from pathlib import Path
from mathutils import Vector, Matrix
from math import sin,cos,pi,sqrt
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
# The original forge authoring toolkit supplies mesh construction functions.
toolkit=here.parent/'embervault'
if not toolkit.exists():raise RuntimeError('Embervault mesh toolkit missing')
sys.path.insert(0,str(toolkit))
from firmament_shapes import Firmament,material,plain
maps,native,out=sys.argv[sys.argv.index('--')+1:];maps=Path(maps)
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
M={k:material(k,maps) for k in ['slate','slate_edge','moonstone','moon_shadow','silver','aged_silver','crystal','violet','aqua','crystal_dark','crystal_edge','cloth']}
# Add a very restrained internal radiance; geometry is opaque rather than
# costly transmission over large mobile combat surfaces.
for k,color,v in [('aqua',(.10,.30,.34),.095),('violet',(.19,.065,.35),.065),('crystal_edge',(.22,.33,.47),.055)]:
 b=M[k].node_tree.nodes.get('Principled BSDF');b.inputs['Emission Color'].default_value=(*color,1);b.inputs['Emission Strength'].default_value=v
M['brass']=M['silver'];M['basalt']=M['slate'];M['basalt_edge']=M['slate_edge'];M['blackiron']=M['aged_silver'];M['copper']=M['silver']
M['starlight']=plain('Small cold starlight inclusion',(.08,.20,.23),.37,.07,((.21,.58,.69),.40))
M['frost']=plain('Cold violet quartz fissure',(.11,.09,.19),.64,.09)
library=bpy.data.collections.new('Fractured Firmament — editable landmarks');scene.collection.children.link(library);forms={}
def new(key):
 f=Firmament(key,library,M);forms[key]=f;return f
def rubble(f,parts,seed):
 for i,(x,y,z,w,d,h) in enumerate(parts):f.rock('Fractured weathered slate scree',(x,y,z),(w,d,h),'slate',5+(i%3),seed+i)
def shard_bed(f,parts,seed):
 for i,(x,y,z,h,w,d,lx,ly) in enumerate(parts):f.split_shard('Individually fractured quartz spur',(x,y,z),h,w,d,(lx,ly),seed+i,i%3)
def arch(f,x,y,z,h,w,thickness,depth,broken=None,silver=True,n=20):
 # Curved pointed arch structure. Separate masonry stones with real
 # depending reveals, curved silver rib and weathered chipped crest.
 def p(a,r):
  return (x+r*cos(a),z+h+r*sin(a)+.20*w*sin(a)**7)
 for j in range(n):
  a0=pi*j/n+.009;a1=pi*(j+1)/n-.009
  if broken and broken[0]<=j<=broken[1]:continue
  a2=(a0+a1)*.5;points=[p(a0,w),p(a2,w),p(a1,w),p(a1,w+thickness),p(a2,w+thickness),p(a0,w+thickness)]
  f.plate('Individually cut lancet arch stone '+str(j),[(px,y-depth*.5,pz) for px,pz in points],depth,'slate',.019)
  if silver:
   for r,mat,t in [(w+.014,'silver',.017),(w+thickness*.82,'aged_silver',.020)]:
    pts=[(*p(a,r),) for a in [a0,a0+(a1-a0)*.25,a2,a0+(a1-a0)*.75,a1]]
    f.sweep('Fitted curved arch silver fillet',[(px,y-depth*.53-.010,pz) for px,pz in pts],[(t,t*1.28)]*len(pts),mat,9)
  if j%4==1:
   px,pz=p(a2,w+thickness*.5);f.star('Worn four-point arch boss',(px,y-depth*.54-.023,pz),.053,.024,'aged_silver')
def carve_long_panel(f,x,y,z,h,w,d,lean,side=1,seed=0):
 # Real dark stone obelisk segment; closed silhouette with asymmetric
 # fracture in its face and stepped lower edge.
 parts=[(x,y,z,w*.40,d*.42),(x+.07*lean,y,z+h*.13,w*.50,d*.47),(x+.34*lean,y,z+h*.41,w*.47,d*.45),(x+.62*lean,y,z+h*.65,w*.41,d*.40),(x+.87*lean,y,z+h*.88,w*.32,d*.34),(x+lean,y,z+h,w*.13,d*.18)]
 f.loft('Long shaped broken observatory spire',parts,'slate',7,.012,True,True)
 # Chisel relief field -- separately fitted contour on the visible plane.
 pts=[(x-w*.22,y-d*.47,z+h*.15),(x+w*.22,y-d*.47,z+h*.15),(x+w*.27+.37*lean,y-d*.45,z+h*.45),(x+w*.12+.81*lean,y-d*.34,z+h*.85),(x+.92*lean,y-d*.24,z+h*.94),(x-w*.13+.80*lean,y-d*.34,z+h*.85),(x-w*.26+.32*lean,y-d*.45,z+h*.43)]
 f.plate('Spire shallow carved face field',pts,.029,'moon_shadow',.008)
 f.sweep('Continuous hammered astral contour',pts+[pts[0]],[(.012,.017)]*(len(pts)+1),'aged_silver',10)
 c=(x+.44*lean,y-d*.505,z+h*.51)
 f.star('Weathered celestial mark',c,w*.19,.015,'silver')
 # Fine longitudinal silverwork radiating from a central four-point mark.
 for k in [-1,1]:
  p=[(c[0]+k*.028,c[1]-.003,c[2]+.04),(x+.61*lean+k*w*.16,y-d*.43,z+h*.70),(x+.80*lean+k*w*.10,y-d*.36,z+h*.84)]
  f.rod('Faint branching chiseled line',p,.009,'silver',8)
  p=[(c[0]+k*.026,c[1]-.003,c[2]-.04),(x+.27*lean+k*w*.20,y-d*.49,z+h*.35),(x+.10*lean+k*w*.12,y-d*.50,z+h*.20)]
  f.rod('Fine ancient inlaid silver line',p,.008,'aged_silver',8)
# ------------------------------------------------------------------
# 1. Crystal pinnacle: enormous asymmetrical three-lobed quartz seam.
f=new('crystal_pinnacle')
rubble(f,[(-.64,-.20,.16,.62,.42,.33),(-.39,.12,.22,.77,.70,.44),(.28,.22,.21,.68,.64,.43),(.68,-.11,.16,.48,.52,.32),(0,-.39,.14,.62,.42,.28)],100)
shard_bed(f,[(-.36,.09,.04,2.06,.26,.24,-.48,.08),(.02,.11,.05,3.16,.42,.35,.56,.23),(.39,.20,.03,2.37,.29,.28,.71,.26),(-.75,.08,.04,1.21,.17,.15,-.24,.10),(.60,-.15,.03,1.37,.17,.15,.32,.18),(-.33,-.32,.02,.85,.14,.11,-.40,-.11),(.19,-.40,.01,.72,.17,.13,.18,-.19),(.80,.13,.01,.87,.15,.13,.35,.08)],427)
# Fragment of an ancient observatory rib caught physically in the growth.
pts=[(-.70,-.37,.17),(-.66,-.33,.52),(-.52,-.35,.77),(-.26,-.36,.91),(.06,-.30,1.00)]
f.sweep('Old silver semicircular observatory remnant',pts,[(.035,.075),(.043,.075),(.047,.071),(.043,.070),(.025,.05)],'aged_silver',12)
f.rock('Broken footing remnant',(-.69,-.34,.14),(.31,.34,.27),'slate',6,711)
# ------------------------------------------------------------------
# 2. Astral gateway: pointed silver arcade and a displaced apex.
f=new('astral_gateway')
for s in [-1,1]:
 f.plinth('Gate pier plinth',s*.81,0,.66,.76,.11)
 f.stepped_pier('Tall divided gateway pilaster',s*.81,0,.19,1.75,.47,.56,.04*s)
 f.stepped_pier('Secondary outer pier',s*1.04,.12,.15,1.33 if s>0 else 1.03,.32,.46,.08*s)
 f.block('Pier impost shoulder',(s*.81,0,1.96),(.54,.63,.14),'slate_edge',.031,.012)
 # Tiny mantle brace below the gable.
 f.star('Gate pier celestial boss',(s*.81,-.34,1.64),.095,.026,'silver')
arch(f,0,0,0,2.01,.72,.23,.40,(6,7),True,23)
# Step platform: actual broad stone treads rather than a single wedge.
for i in range(4):
 z=.058+i*.066
 f.block('Weathered entry tread',(0,-.75+i*.19,z),(1.37-i*.09,.27,.11+i*.064),'slate_edge',.027,.012)
# Secondary diagonal rib rises outside the broken gable.
for s,h in [(-1,2.95),(1,2.72)]:
 p=[(s*1.10,.13,.39),(s*1.21,.10,1.42),(s*1.16,.11,2.19),(s*.73,.11,h)]
 f.sweep('Broken buttress weathered stone rib',p,[(.075,.11),(.063,.09),(.072,.11),(.035,.046)],'slate_edge',10)
 f.rod('Battered silver buttress edge',[(x,y-.08,z) for x,y,z in p],.017,'silver')
# Suspended four-point centerpiece and actual pendants.
f.star('Gate hanging lodestar',(0,-.16,2.66),.18,.045,'silver')
for x,z in [(-.30,2.53),(.27,2.49)]:
 f.rod('Old pendulum wire',[(x,-.105,z+.39),(x,-.10,z)],.009,'aged_silver',8)
 f.star('Dangling ornamental point',(x,-.105,z-.07),.093,.020,'silver')
f.rod('Suspension trace across aperture',[(-.63,-.15,2.50),(-.34,-.15,2.62),(0,-.16,2.66),(.33,-.15,2.62),(.59,-.15,2.48)],.012,'aged_silver',10)
f.torn_banner('Torn violet banner on broken buttress',1.14,.08,2.09,.32,.94,67)
shard_bed(f,[(-.94,-.25,.04,.64,.12,.11,-.12,-.04),(1.02,-.25,.04,.59,.11,.10,.13,-.05),(1.17,.16,.03,.82,.12,.11,.19,.03)],331)
rubble(f,[(-1.18,-.13,.08,.27,.21,.19),(.93,-.54,.10,.36,.25,.22),(1.25,.21,.09,.27,.33,.18)],713)
# ------------------------------------------------------------------
# 3. Split spire: lean, opposing fractured architectural fingers, crescent
# relief and a hanging quartz inclusion between them.
f=new('split_spire')
f.plinth('Split spire fractured foundation',0,0,1.55,.91,.10)
carve_long_panel(f,.19,.06,.17,3.04,.61,.56,.40,seed=18)
carve_long_panel(f,-.44,-.02,.13,1.96,.47,.43,-.24,seed=19)
# Chased half-moon inlay integrated on the main face.
x=.43;y=-.245;z=1.94
f.crescent('Inset small waning crescent',(x,y,z),.28,.13,.27,.037,'silver',.26,24)
f.rod('Long slender split spire suspended silver needle',[(-.05,-.11,.35),(-.05,-.11,2.14),(.04,-.11,2.94)],.024,'aged_silver')
f.star('Slender needle finial',(.045,-.11,2.90),.12,.036,'silver')
f.ring('Spire crystal pendulum eye',(-.04,-.11,1.94),(0,1,0),.065,.014,'silver',26,8)
f.split_shard('Suspended faceted star shard',(-.045,-.14,1.43),.70,.13,.105,(.08,.02),817,2)
p=[(-.80,-.36,.27),(-.59,-.34,.52),(-.30,-.34,.65),(.03,-.34,.68)]
f.sweep('Broken arched spire buttress',p,[(.045,.075),(.055,.088),(.046,.078),(.036,.06)],'slate_edge',12)
f.rod('Worn silver buttress strip',[(x,y-.05,z) for x,y,z in p],.016,'silver')
rubble(f,[(-.74,-.37,.13,.42,.30,.26),(.51,-.27,.12,.40,.36,.24),(.35,.34,.12,.42,.32,.24)],457)
# ------------------------------------------------------------------
# 4. Shard boulder: true open geode with layered shell and interior
# facets. The cavity is an open volume, not a bright opaque sticker.
f=new('shard_boulder')
cx,cy,cz=0,.03,.49;rx,rz,ry=.88,.52,.58;n=14
# Rings fan from an open front lip into a curved back bowl. Hard irregular
# broad planes and dark outside shell; colored quartz faceted inner shell.
vs=[];fs=[];tags=[]
for k,(fac,yy) in enumerate([(1.0,-.22),(.95,.06),(.79,.38),(.45,.55),(.08,.58),(.82,-.25),(.76,.00),(.58,.26),(.24,.40),(.025,.42)]):
 for j in range(n):
  a=2*pi*j/n;rr=1+.09*sin(j*3.5+k*.7)
  vs.append((cx+cos(a)*rx*fac*rr,cy+yy,cz+sin(a)*rz*fac*rr))
for k in [0,1,2,3,5,6,7,8]:
 for j in range(n):
  a=k*n+j;b=k*n+(j+1)%n
  fs.extend([(a,b,b+n),(a,b+n,a+n)] if k<5 else [(a,b+n,b),(a,a+n,b+n)])
  tags.extend(['slate' if k<5 else ['crystal_dark','violet','crystal','aqua'][(j//2+1)%4] if k<8 else 'crystal_dark']*2)
for j in range(n):
 a=j;b=(j+1)%n;fs.append((a,a+5*n,b+5*n,b));tags.append('slate_edge')
fs.extend([tuple(4*n+j for j in range(n)),tuple(reversed([9*n+j for j in range(n)]))]);tags.extend(['slate','crystal_dark'])
o=f.make('Broken hollow slate geode shell with cut quartz lining',vs,fs,'slate',.007,False,1.4)
mats=['slate','slate_edge','crystal_dark','violet','crystal','aqua']
for m in mats[1:]:o.data.materials.append(M[m])
for p,t in zip(o.data.polygons,tags):p.material_index=mats.index(t)
# Crystal grows within the open interior and at the broken perimeter.
shard_bed(f,[(-.36,.07,.19,.49,.10,.10,-.06,-.11),(.07,.12,.13,.64,.15,.11,.08,-.10),(.37,.13,.22,.43,.13,.10,.10,-.12),(-.66,-.16,.04,.52,.11,.08,-.08,-.05),(.63,-.15,.03,.32,.09,.07,.12,-.04)],627)
rubble(f,[(-.80,.05,.20,.39,.44,.41),(.74,.17,.19,.41,.42,.38),(-.30,.44,.31,.65,.43,.56),(.27,.49,.36,.65,.44,.62),(-.59,-.32,.08,.44,.32,.17),(.58,-.29,.08,.34,.28,.16)],911)
# ------------------------------------------------------------------
# 5. Crystal arch: fractured opposing architectural rib hosted by crystal.
f=new('crystal_arch')
for s in [-1,1]:
 f.plinth('Riven observatory arch plinth',s*.69,.05,.69,.87,.10)
 f.stepped_pier('Short broken silver pillar',s*.69,.05,.18,1.34 if s<0 else 1.64,.50,.48,s*.11)
arch(f,0,.05,0,1.84,.64,.19,.36,(5,11),True,19)
# Partial second rib and suspended fractured crown; intentional gap.
arch(f,0,.19,.0,1.99,.76,.14,.18,(0,8),False,19)
for s,h in [(-1,1.72),(1,2.22)]:
 shard_bed(f,[(s*.72,.09,.04,h,.22,.19,s*.19,.13),(s*.90,-.21,.03,h*.58,.13,.11,s*.25,-.05),(s*.48,-.29,.02,h*.34,.11,.09,-s*.06,-.06)],129+int(s)*17)
f.split_shard('Detached keystone prism',(0,-.10,2.26),.63,.14,.096,(.08,.06),293,2)
f.star('Riven keystone silver mark',(0,-.24,2.58),.077,.018,'silver')
f.torn_banner('Lost violet pennant',-.93,.15,1.64,.23,.70,91)
rubble(f,[(-.93,-.35,.09,.44,.37,.20),(.91,-.29,.10,.39,.33,.21),(0,.31,.07,.42,.30,.17)],444)
# ------------------------------------------------------------------
# 6. Armillary: hollow mechanical silver hoops with visible thickness,
# graduations, pivot caps, spokes, actual star-shaped ornaments.
f=new('armillary')
f.plinth('Armillary octagonal stone footing',0,0,1.44,1.20,.11)
f.loft('Flared sculpted astronomer pedestal',[(0,0,.18,.55,.47),(0,0,.26,.51,.43),(0,0,.39,.39,.34),(0,0,.62,.25,.22),(0,0,.78,.23,.21),(0,0,.86,.35,.32),(0,0,.92,.39,.36)],'slate',10,.027,True,True)
for j in range(6):
 a=j*2*pi/6;x=.32*cos(a);y=.28*sin(a)
 f.stepped_pier('Armillary base Gothic pilaster',x,y,.23,.42,.12,.15,.02*cos(a),False)
f.loft('Actual pivot stand turned silver',[(0,0,.91,.27,.24),(0,0,.99,.31,.29),(0,0,1.05,.20,.18),(0,0,1.17,.12,.12),(0,0,1.25,.22,.22),(0,0,1.31,.12,.12)],'silver',42,0,True)
center=Vector((0,0,2.13))
for j,(axis,R) in enumerate([((0,1,.08),.88),((.82,.32,.47),.73),((.21,-.21,.95),.61)]):
 n=Vector(axis).normalized();u=n.cross(Vector((0,0,1)))
 if u.length<.01:u=n.cross(Vector((0,1,0)))
 u.normalize();v=n.cross(u).normalized()
 # broad wrapped band with actual flat ribbon section, inner and outer rims
 p=[center+R*(u*cos(a)+v*sin(a)) for a in [2*pi*k/72 for k in range(72)]]
 f.sweep('Continuous armillary meridian band '+str(j),p,[(.023,.061 if j==0 else .038)]*len(p),'aged_silver' if j%2 else 'silver',12,True,False)
 for sign in [-1,1]:
  f.ring('Fitted thin armillary edge hoop',center+n*sign*.037,n,R,.011,'silver',64,8)
 # Tick bars are actually embossed strips on a plate, not diffuse decals.
 for k in range(24 if j==0 else 12):
  a=k*2*pi/(24 if j==0 else 12);q=center+R*(u*cos(a)+v*sin(a));radial=(q-center).normalized()
  f.rod('Raised measuring graduation',[q+radial*.022-n*.027,q+radial*.023+n*(.035 if k%4==0 else .013)],.0065,'moonstone',6)
 for s in [-1,1]:
  q=center+u*R*s
  f.flange('Armillary pivot pin',q,u*s,.079,.046,'silver',6)
# deliberately suspended core, shard facets visible between rings
f.split_shard('Large suspended smoked celestial quartz core',(-.08,.0,1.66),.96,.25,.24,(.14,-.02),776,1)
f.split_shard('Smaller cold crystal core facet',(.08,.04,1.77),.73,.12,.13,(.16,.03),777,2)
# Distinct incomplete external meridian. Includes engraved dial ends.
f.arc('Broken outer crescent meridian with real gaps',center,1.08,.037,(0,1,.14),-.40,3.20,'aged_silver',52)
for x,z in [(-1.07,2.13),(0,3.19)]:
 f.star('Armillary celestial endpoint',(x,-.10,z),.103,.035,'silver')
 f.rod('Lodestar mounting pin',[(x,-.06,z-.08),(x*.83,-.03,z-.19)],.014,'aged_silver',9)
for s in [-1,1]:
 f.rod('Suspended fine silver instrument weight',[(s*.71,-.13,1.98),(s*.71,-.13,1.40)],.009,'aged_silver',8)
 f.star('Instrument plumb weight',(s*.71,-.13,1.33),.075,.030,'silver')
# ------------------------------------------------------------------
# 7. Astral obelisk: taller narrow single relief monument and fitted
# crescent finial, unlike the split spire.
f=new('astral_obelisk')
f.plinth('Astral stepped monument base',0,0,1.19,.98,.12)
f.loft('Carved slanted foot',[(0,0,.19,.52,.41),(0,0,.30,.46,.36),(0,0,.40,.35,.30)],'moon_shadow',8,.019,True,True)
carve_long_panel(f,0,.04,.36,2.57,.70,.59,.065,seed=25)
for z,r,w in [(1.06,.27,.30),(1.60,.26,.35),(2.16,.24,.29)]:
 # shallow real crescent lunette around an inset star, clipped at column edges
 f.crescent('Carved small astronomical crescent',(0,-.29,z),r,r*.50,r*.96,.043,'aged_silver',-.18,25)
 f.star('Quartz glint in lunette',(.043,-.32,z),.052,.015,'starlight')
f.split_shard('Astral obelisk surviving finial',(.045,.02,2.68),.61,.16,.13,(.06,.04),455,2)
rubble(f,[(-.44,-.23,.085,.31,.31,.18),(.43,.30,.10,.35,.31,.20)],588)
# ------------------------------------------------------------------
# 8. Shard cluster: low recognizable existing rime patch, a genuine bed of
# irregular fractured crystals, not an array of identical rotated polygons.
f=new('shard_cluster')
rubble(f,[(-.31,-.07,.095,.40,.34,.19),(.13,-.08,.11,.42,.40,.22),(.40,.14,.13,.41,.29,.24),(-.28,.18,.15,.42,.34,.29)],587)
shard_bed(f,[(-.31,.07,.04,.81,.15,.11,-.15,.09),(.08,.11,.03,1.48,.22,.18,.22,.17),(.40,.06,.02,1.02,.16,.12,.29,.09),(-.52,-.06,.02,.60,.11,.10,-.22,-.04),(.07,-.28,.02,.47,.12,.08,.03,-.17),(.46,-.25,.02,.41,.10,.09,.16,-.07),(-.15,-.26,.02,.39,.09,.07,-.07,-.14)],481)
# ------------------------------------------------------------------
# 9. Star dais: horizontal sector-cut dial, six small supports, actual
# recessed central quartz. Separate radial plates and aged lunar crest.
f=new('star_dais')
for j in range(6):
 a=2*pi*j/6+.18;x=cos(a)*.69;y=sin(a)*.60
 f.plinth('Dais bearing foot',x,y,.37,.37,.08)
 f.stepped_pier('Dais short fluted support',x,y,.13,.57,.28,.29,.015*cos(a),True)
# ring dial, individual slabs with radial joints and broken side section
for j in range(16):
 if j in (2,3):continue
 a0=2*pi*j/16+.013;a1=2*pi*(j+1)/16-.013
 vs=[]
 for z in [.72,.84]:
  for r in [.19,.94]:
   vs.extend([(r*cos(a0),.90*r*sin(a0),z),(r*cos((a0+a1)/2),.90*r*sin((a0+a1)/2),z),(r*cos(a1),.90*r*sin(a1),z)])
 fs=[(0,1,2,5,4,3),(6,9,10,11,8,7),(0,6,7,1),(1,7,8,2),(2,8,11,5),(5,11,10,4),(4,10,9,3),(3,9,6,0)]
 f.make('Individual radial carved star dial slab',vs,fs,'slate',.016,False,1.4)
 f.sweep('Worn silver outer dial edge',[(.89*cos(a0+(a1-a0)*k/8),.89*.90*sin(a0+(a1-a0)*k/8),.854) for k in range(9)],[.011]*9,'silver',8)
 p0=(.31*cos(a0),.28*sin(a0),.857);p1=(.79*cos(a0),.71*sin(a0),.857)
 f.rod('Ancient notch inlaid onto stone dial',[p0,p1],.008,'aged_silver',8)
for R in [.22,.40,.62]:
 for lo,hi in [(0,2*pi*2/16),(2*pi*4/16,2*pi)]:
  f.sweep('Broken astral dial fitted metal ring',[(R*cos(lo+(hi-lo)*k/44),R*.90*sin(lo+(hi-lo)*k/44),.857) for k in range(45)],[.010]*45,'aged_silver',8)
f.loft('Actual carved core socket',[(0,0,.68,.25,.23),(0,0,.78,.31,.29),(0,0,.84,.25,.23),(0,0,.88,.16,.15)],'moonstone',24,.01,True)
f.split_shard('Cold quartz star dial pointer',(0,0,.83),.80,.17,.15,(.09,.03),561,2)
# Cratered crescent erected on a backing plinth at rear of dial.
f.crescent('Small cratered dials surviving lunar crest',(-.25,.44,1.25),.63,.32,.59,.12,'moonstone',.35,34)
rubble(f,[(.83,.09,.08,.31,.28,.17),(.69,-.37,.09,.38,.30,.18)],656)
# ------------------------------------------------------------------
# 10. Broken bridge: real grounded split stone stair/rail assembly
# with drop-off fractured slabs. Existing collision footprint retained.
f=new('broken_bridge')
for j,(x,z,w) in enumerate([(-1.10,.09,.48),(-.69,.18,.46),(-.27,.29,.43),(.15,.38,.45),(.56,.48,.43),(.95,.59,.40)]):
 f.block('Actual chipped bridge tread',(x,0,z),(w,.96,.18),'slate',.032,.019,.025*sin(j))
 # Stone bearing underpinning: no floating staircase physics.
 if j>0:f.rock('Fractured support masonry',(x,.08,z*.42),(w*.85,.76,z*.87),'slate',6,400+j)
 # narrow, physically modeled silver inlay along actual tread.
 f.rod('Faint inlaid tread contour',[(x-w*.37,-.35,z+.098),(x-w*.08,-.15,z+.101),(x+w*.35,.12,z+.100)],.008,'aged_silver',8)
for s in [-1,1]:
 for j,x in enumerate([-1.04,-.32,.39]):
  z=.10+j*.19;dy=s*.40
  f.stepped_pier('Bridge damaged rail pier',x,dy,z,.49,.20,.21,.025,False)
  f.block('Bridge silver-trimmed broken cap',(x,dy,z+.52),(.25,.27,.071),'slate_edge',.019,.009)
  if j==2 and s>0:continue
  if j<2:
   nx=x+.73;nz=z+.19;pts=[(x,dy,z+.48),(x+.17,dy,z+.54),(x+.40,dy,z+.58),(nx,dy,nz+.48)]
   f.sweep('Curved sloping bridge balustrade stone',pts,[(.035,.046)]*4,'slate_edge',10)
   f.rod('Silver balustrade crown',[(a,b,c+.038) for a,b,c in pts],.013,'silver')
   # real latticed pointed arched infill beneath each sloping rail
   for t in [.31,.68]:
    xx=x+t*.73;zz=z+t*.19
    p=[(xx-.13,dy,zz+.10),(xx-.10,dy,zz+.27),(xx,dy,zz+.39),(xx+.10,dy,zz+.27),(xx+.13,dy,zz+.10)]
    f.rod('Crafted pointed open rail rib',p,.018,'aged_silver',9)
# One jagged unsupported outward section at the original broken end;
# bridge bed and rubble remain inside physical module.
f.rock('Fallen bridge slab on ground',(1.00,-.28,.10),(.43,.44,.22),'slate',5,554)
shard_bed(f,[(.97,.35,.04,.69,.11,.10,.13,.10),(-.85,-.46,.02,.25,.08,.07,-.11,-.04)],929)
# ------------------------------------------------------------------
# 11. Split column: twin unequal-degree fracture plane and original
# silver detailing on a narrow surviving architectural connection.
f=new('split_column')
for s,h,lean in [(-1,2.57,-.25),(1,1.85,.32)]:
 f.plinth('Split column bearing',s*.39,.01,.7,.65,.105)
 f.stepped_pier('Surviving ribbed column base',s*.39,.03,.18,h*.73,.56,.51,lean*.55)
 f.rock('Actual broken upper masonry',(s*.39+lean*.56,.04,h*.83),(.48,.45,h*.39),'slate',7,770+int(s))
 p=[(s*.39-s*.20,-.245,.35),(s*.39-s*.15+lean*.34,-.21,.85),(s*.39+lean*.52,-.22,h*.70)]
 f.rod('Fragmented silver vertical inlay',p,.018,'aged_silver')
f.split_shard('Cold quartz suspended by both pillar fractures',(0,-.07,1.46),.85,.16,.12,(.13,.03),799,2)
p=[(-.46,.07,2.28),(-.29,.07,2.47),(-.03,.07,2.55),(.24,.07,2.42)]
f.sweep('Broken connecting stone arch rib',p,[(.045,.075),(.046,.076),(.043,.072),(.024,.042)],'slate_edge',10)
f.rod('Broken silver edge rib',[(x,y-.052,z) for x,y,z in p],.012,'silver')
rubble(f,[(-.74,-.20,.09,.35,.32,.18),(.74,.21,.11,.37,.37,.23)],670)
# ------------------------------------------------------------------
# 12. Moon marker: substantial cratered moon crescent and broken
# architectural frame. Broad layered silhouette with actual voids.
f=new('moon_marker')
f.plinth('Moon monument carved foundation',0,0,1.57,.96,.13)
for s in [-1,1]:
 f.stepped_pier('Lunar monument frame pillar',s*.63,.12,.21,1.47 if s<0 else 1.20,.39,.43,s*.08)
f.crescent('Monument fractured cratered moon',(0,.15,2.12),1.04,.49,.93,.20,'moonstone',.38,55,(.54,.59))
f.crescent('Outer broken observatory moon rim',(-.02,.24,2.15),1.14,.57,1.10,.065,'aged_silver',.38,48,(.22,.62))
# Architectural crescent-shaped rib supporting the front piece without
# making an opaque solid disc.
p=[(-.76,-.15,.28),(-.64,-.16,.76),(-.47,-.18,1.14),(-.17,-.19,1.39),(.15,-.18,1.48),(.49,-.14,1.53),(.76,-.08,1.77)]
f.sweep('Crescent swooping dark stone base rib',p,[(.043,.082),(.050,.095),(.055,.105),(.056,.11),(.049,.085),(.040,.064),(.025,.045)],'slate',12)
f.rod('Worn crescent silver base edge',[(x,y-.063,z) for x,y,z in p],.023,'silver',12)
f.split_shard('Cold moon marker suspended quartz',(.14,-.08,1.71),.94,.15,.13,(.09,.04),143,2)
f.split_shard('Tiny satellite quartz fragment',(.54,-.06,2.10),.35,.068,.049,(.03,.03),144,1)
# Narrow Gothic lancet openings in the actual base facade and star boss.
for x,y,h,w in [(-.59,-.16,.92,.23),(.60,-.12,.69,.20)]:
 for s in [-1,1]:
  f.stepped_pier('Miniature actual lancet support',x+s*w,y,.18,h-.06,.13,.17,s*.02,False)
 arch(f,x,y,.10,h,w,.075,.16,None,True,13)

for s in [-1,1]:f.star('Tiny lunar frame ornament',(s*.63,-.30,.75),.072,.016,'silver')
rubble(f,[(-.72,-.26,.13,.42,.37,.26),(.64,-.26,.12,.42,.29,.24),(-.31,-.44,.08,.42,.27,.16)],868)
shard_bed(f,[(-.85,.03,.04,.56,.11,.09,-.10,.05),(.81,.16,.03,.65,.12,.09,.10,.06),(-.36,-.30,.03,.45,.09,.08,-.06,-.06)],792)
# ------------------------------------------------------------------
# Six low, render-only ground details from the native kit. These compact
# derivatives remain much smaller than any interactive telegraph or enemy.
f=new('rift_cover_0');rubble(f,[(-.19,-.04,.04,.24,.18,.09),(.10,.10,.05,.25,.21,.12),(.23,-.09,.03,.14,.11,.06)],730)
f=new('rift_cover_1');shard_bed(f,[(-.14,.02,.01,.22,.069,.058,-.04,.01),(.11,.08,.01,.29,.073,.067,.06,.03),(.03,-.12,.01,.15,.051,.047,.01,-.03)],446)
f=new('rift_cover_2')
for j,(x,y,d) in enumerate([(-.18,.04,.22),(.09,.10,.18),(.19,-.09,.17)]):
 f.rock('Broken pale ceramic moonstone splinter',(x,y,.034),(d,d*.78,.07),'moon_shadow',5,650+j)
f=new('rift_cover_3')
p=[(-.25,.10,.04),(-.16,-.03,.046),(.02,-.11,.05),(.19,-.06,.045),(.27,.07,.043)]
f.sweep('Discarded bent silverwork fragment',p,[(.023,.033)]*5,'aged_silver',10)
f.rock('Stone splinter under broken rib',(.07,.09,.035),(.21,.16,.07),'slate',6,340)
f=new('rift_cover_4')
f.rock('Shallow shattered observatory flagstone',(0,0,.048),(.49,.35,.095),'slate',6,663)
f.rod('Faint silver flagstone fillet',[(-.19,-.11,.104),(-.09,.02,.105),(.13,.11,.104)],.009,'aged_silver',8)
f=new('rift_cover_5')
f.rock('Quiet low quartz deposit',(-.06,0,.055),(.31,.24,.11),'slate',6,892)
f.split_shard('Tiny crystalline spur',(.03,.02,.025),.20,.059,.047,(.055,.012),889,1)
f.rock('Cold fractured shard crumb',(.21,.07,.034),(.17,.13,.07),'moon_shadow',5,891)
# ------------------------------------------------------------------
# Separate editable original sculpture gallery with studio lights.
for i,(key,f) in enumerate(forms.items()):
 print('Module',key,'parts',len(f.root.children),'bounds',f.normalize(),flush=True)
 f.root.location=((i%4-1.5)*4.5,(i//4-2)*4.8,0)
def lamp(name,pos,color,w,size):
 d=bpy.data.lights.new(name,'AREA');d.color=color;d.energy=w;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(-o.location+Vector((0,0,1))).to_track_quat('-Z','Y').to_euler()
lamp('Cool celestial studio key',(-6,-9,12),(.84,.92,1),2200,7)
lamp('Cold silver rim',(8,-2,8),(.54,.71,1),1900,5)
lamp('Quiet front bounce',(0,-6,5),(.87,.82,1),750,5)
lamp('Violet rear rim',(1,8,10),(.69,.48,1),1900,6)
world=bpy.data.worlds.new('Fractured midnight studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.029,.035,.057,1);world.node_tree.nodes['Background'].inputs[1].default_value=.55;scene.world=world
camd=bpy.data.cameras.new('Native art review');cam=bpy.data.objects.new('Native art review',camd);scene.collection.objects.link(cam);scene.camera=cam;cam.location=(11,-21,16);cam.rotation_euler=(Vector((0,0,1.2))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=23
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False;scene.render.resolution_x=1040;scene.render.resolution_y=790;scene.render.resolution_percentage=100
bpy.ops.wm.save_as_mainfile(filepath=native,compress=True)
if out!='native-only':
 from export_firmament import export_gallery
 export_gallery({k:f.root for k,f in forms.items()},out)
