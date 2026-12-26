"""Original Embervault landmark gallery, designed for the existing 12 scenery
slots. High detail native parts, one grouped near and far mesh per module.
Run Blender headless: -b -P embervault.py -- MAPS_DIR MASTER.blend GAME.glb
"""
import bpy,math,sys,random
from pathlib import Path
from mathutils import Vector,Matrix
from math import sin,cos,pi,sqrt
sys.path.insert(0,str(Path(__file__).resolve().parent))
from forge_shapes import Forge,material,plain,rng
maps,native,out=sys.argv[sys.argv.index('--')+1:];maps=Path(maps)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
M={k:material(k,maps) for k in ['basalt','basalt_edge','firebrick','firebrick_ash','iron','blackiron','tarnished_copper','worn_brass','slag','soot','obsidian','coal']}
M['copper']=M['tarnished_copper'];M['brass']=M['worn_brass']
M['ember']=plain('cooling ember',(.056,.015,.003),.87,.02,((.92,.085,.008),.55))
M['fire']=plain('forge heart',(.23,.032,.002),.66,0,((1,.080,.003),1.5))
M['fire_hot']=plain('yellow molten iron',(.46,.14,.008),.45,.0,((1,.32,.012),1.75))
M['ore']=plain('weathered mineral copper inclusion',(.105,.037,.015),.85,.18)
M['vein']=plain('dim heat deep in volcanic fissure',(.085,.011,.003),.89,.06,((.50,.038,.002),.2))
library=bpy.data.collections.new('Embervault • native ironwork and basalt');scene.collection.children.link(library);forge={}
def new(key):
 f=Forge(key,library,M);forge[key]=f;return f
def anglept(x,z,r,a,y):return (x+r*cos(a),y,z+r*sin(a))
def column_bricks(f,x,y,sz,w,d,height,start=.18,brick=True):
 n=max(2,round(height/.19));h=height/n
 for j in range(n):
  z=start+(j+.5)*h
  f.block('Weathered ashlar bearing course',(x,y,z),(w*(1+.035*sin(j*2.1)),d,h*.96),'firebrick_ash' if brick and j%4==0 else 'firebrick' if brick else 'basalt',.018,.008)
def arch(f,x,y,base_z,inner,outer,height,depth,mat='basalt',segments=13,point=.18):
 # Genuine open lancet arch. The pointed crown is built from separate
 # voussoirs, with an inner reveal and individually chiseled front surfaces.
 def coords(theta,r):
  a=theta;return (x+r*cos(a),base_z+height+r*sin(a)+point*sin(a)**6)
 for j in range(segments):
  a0=j*pi/segments+.009;a1=(j+1)*pi/segments-.009
  mid=(a0+a1)*.5
  p=[coords(a0,inner),coords(mid,inner),coords(a1,inner),coords(a1,outer),coords(mid,outer),coords(a0,outer)]
  f.plate('Chiseled Gothic voussoir '+str(j),[(u,y-.5*depth,z) for u,z in p],depth,mat,.018)
  # Narrow forged front architrave, separate stepped contour with fitted
  # copper edge. Dark metal does not obscure the actual masonry joints.
  p=[coords(a0,outer-.055),coords(mid,outer-.055),coords(a1,outer-.055),coords(a1,outer+.005),coords(mid,outer+.005),coords(a0,outer+.005)]
  f.plate('Forged architrave '+str(j),[(u,y-depth*.53-.015,z) for u,z in p],.04,'copper',.008)
# ------------------ iron furnace, distinctive curved shell -----------------
f=new('iron_furnace');f.foundation(2.35,1.73,.18)
# Actual rear and side firebrick chamber; central opening remains a volume.
for j in range(9):
 z=.29+j*.18
 for s in [-1,1]:
  for k in range(3):
   f.block('Heat-crazed firebrick flank',(s*.86,-.17+k*.43,z),(.26,.417,.171),'firebrick_ash' if (j+k)%4==0 else 'firebrick',.016,.007)
 for k in range(5):
  f.block('Firebox back wall',(-.72+k*.36+(j%2-.5)*.055,.67,z),(.35,.22,.17),'firebrick_ash' if (j+k)%3==0 else 'firebrick',.014,.005)
# Stone plinth and a deep open door with black interior and hot rear fire.
f.block('Furnace hearth stone',(0,-.31,.28),(1.46,1.13,.19),'basalt_edge',.026,.012)
for s in [-1,1]:
 column_bricks(f,s*.62,-.58,.2,.35,.39,.68,.36)
 f.block('Hearth pier heavy iron shoe',(s*.63,-.59,.35),(.39,.46,.22),'blackiron',.028,.006)
arch(f,0,-.58,.36,.47,.70,.65,.34,'firebrick_ash',13,.14)
# Layered helmet-like segmented forge roof: hand-authored cross sections.
# Each broad curved iron plate is a rounded hood around the opening, and
# the visible protruding lower edge forms its own physical bevel contour.
def hood(f,segments,rows):
 for j in range(segments):
  a0=pi*j/segments+.016;a1=pi*(j+1)/segments-.016
  vs=[];fs=[];steps=7
  for k,(z,y,rx,rise) in enumerate(rows):
   for q in range(steps):
    a=a0+(a1-a0)*q/(steps-1)
    xx=rx*cos(a);zz=z+rise*sin(a)+.048*sin(a)**7
    yy=y+.16*(1-sin(a))+.026*sin(q*pi/(steps-1))
    vs.append((xx,yy,zz))
  n=len(vs)
  # Second layer real plate thickness, with sealed perimeter.
  vs.extend([(x,y+.07,z-.025) for x,y,z in vs])
  for k in range(len(rows)-1):
   for q in range(steps-1):
    a=k*steps+q;b=a+1;fs.extend([(a,b,b+steps,a+steps),(a+n,a+steps+n,b+steps+n,b+n)])
  perimeter=list(range(steps))+[k*steps+steps-1 for k in range(1,len(rows))]+list(range(n-2,n-steps-1,-1))+[k*steps for k in range(len(rows)-2,0,-1)]
  for i,a in enumerate(perimeter):b=perimeter[(i+1)%len(perimeter)];fs.append((a,a+n,b+n,b))
  f.make('Overlapping hand-forged furnace hood panel '+str(j),vs,fs,'iron',.012,True,1.35)
  edge=[vs[q] for q in range(steps)]
  f.rod('Peened copper hood lip',[(x,y-.016,z-.005) for x,y,z in edge],.024,'copper',12)
  for k in [1,3]:
   x,y,z=vs[k*steps+steps//2];f.rivet('Furnace hood rivet',(x,y-.015,z),(0,-1,.1),.026)
hood(f,7,[(.88,-.86,.74,.57),(1.02,-.87,.83,.65),(1.26,-.77,.88,.63),(1.52,-.57,.82,.53),(1.77,-.33,.64,.30),(1.92,-.16,.37,.13)])
# Distinctive pointed embossed faceplate fillets follow hood curvature.
for s in [-1,1]:
 path=[(s*u,y,z) for u,y,z in [(0,-.997,1.67),(.17,-.997,1.52),(.48,-.91,1.42),(.68,-.78,1.55),(.45,-.88,1.73),(.20,-.70,1.96),(.06,-.63,2.13)]]
 f.plate('Forged flame-like crest lobe',path,.054,'blackiron',.018)
 f.sweep('Raised chased copper flame crest',path[1:6],[(.019,.032),(.019,.027),(.018,.024),(.013,.022),(.006,.011)],'copper',12)
 for j in [1,3,5]:
  x,y,z=path[j];f.rivet('Crest hammered fastener',(x,y-.014,z),(0,-1,.15),.021,'brass')
# Actual rear fire mass, ember bed and glowing irregular flame tongues.
f.block('Hot refractory firebox inner back',(0,.48,.78),(1.05,.10,.81),'ember',.025,.01)
for j in range(4):
 for k in range(5):
  f.block('Glowing firebrick heat zones',(-.42+k*.21,.375,.46+j*.17),(.197,.045,.15),'fire' if j<2 and (j+k)%3 else 'ember',.007,.003)
f.embers(0,-.18,.41,2.1)
for j in range(9):
 x=(j-4)*.105;y=.13+.09*sin(j*2.7);h=.20+.23*(.5+.5*sin(j*3.1))
 f.loft('Molten fire tongue',[(x,y,.43,.074,.046),(x+.005,y,.43+h*.21,.086,.052),(x+.015,y,.43+h*.42,.066,.037),(x+.03*sin(j),y-.018,.43+h*.67,.037,.026),(x+.041*sin(j+1),y-.014,.43+h*.87,.018,.013),(x+.053*sin(j+1),y,.43+h,.004,.003)],'fire_hot' if j%3==1 else 'fire',22)
# Hearth grille is actual forged iron, separate from the emissive interior.
for j in range(6):
 x=(j-2.5)*.175;f.rod('Firebox grate bar',[(x,-.69,.42),(x,-.69,.61)],.019,'blackiron')
f.rod('Firebox upper grate rail',[(-.53,-.69,.61),(.53,-.69,.61)],.027,'copper')
# Tapered exhaust flue with proper wall thickness and hollow lip.
f.loft('Tall swept exhaust chimney',[(.24,.18,1.75,.32,.29),(.24,.18,1.93,.29,.26),(.23,.19,2.20,.25,.23),(.20,.20,2.80,.19,.185),(.19,.20,3.12,.21,.20),(.19,.20,3.20,.22,.22)],'blackiron',36,0,False)
f.loft('Hollow exhaust tube lip',[(.19,.20,3.14,.22,.22),(.19,.20,3.24,.26,.26),(.19,.20,3.28,.25,.25),(.19,.20,3.28,.17,.17),(.19,.20,3.13,.17,.17)],'copper',36,0,False)
for z,r in [(2.05,.314),(2.39,.255),(2.94,.222)]:f.flange('Stack bearing flange',(.22,.19,z),(0,0,1),r,.075,'copper',8)
# Curved side pipe, real elbow flanges and handwheel.
for s in [-1,1]:
 pts=[(s*.99,.12,.28),(s*1.08,.12,.40),(s*1.08,.12,.74),(s*1.07,.12,1.26),(s*1.04,.12,1.65),(s*.95,.13,1.83),(s*.80,.18,1.91),(s*.43,.20,1.91)]
 f.rod('Bellows supply curved pipe',pts,.108,'blackiron',24)
 for z in [.50,1.22,1.64]:f.flange('Pipe flange',(s*1.08,.12,z),(0,0,1),.145,.055,'copper',6)
 f.valve('Draft regulator valve',(s*1.08,-.055,1.13),(0,-1,0),.18)
 # Caged glowing draft window on front flank.
 f.plate('Pointed draft vent frame',[(s*.78-.12,-.69,.77),(s*.78+.12,-.69,.77),(s*.78+.12,-.69,1.19),(s*.78,-.69,1.29),(s*.78-.12,-.69,1.18)],.06,'copper',.02)
 f.block('Draft vent inner glow',(s*.78,-.72,1.00),(.16,.06,.29),'fire',.01,.002)
 for j in [-1,0,1]:f.rod('Vent cage rib',[(s*.78+j*.063,-.765,.84),(s*.78+j*.063,-.77,1.13)],.017,'blackiron')
 # Side brick sill with buttresses and actual peened fasteners at foot.
 f.block('Canted cast foot',(s*.84,-.68,.24),(.32,.40,.25),'iron',.033,.006)
# --------------------- ruined foundry arch ------------------------------
f=new('foundry_arch')
for s in [-1,1]:
 f.block('Basalt pier footing',(s*.88,0,.10),(.69,.78,.20),'basalt',.04,.02)
 for j in range(8):
  z=.26+j*.22
  f.block('Staggered firebrick jamb',(s*.88+(j%2-.5)*.025,0,z),(.43,.47,.207),'basalt' if j%3 else 'firebrick',.022,.014)
  f.block('Rough outer ashlar backing',(s*1.12,.07,z),(.27,.42,.205),'basalt',.025,.012)
 f.block('Molded arch impost',(s*.88,0,1.94),(.58,.60,.17),'iron',.036,.007)
 for q in range(3):f.rivet('Pier fillet rivet',(s*.87,-.26,.57+q*.46),(0,-1,0),.035)
 f.rod('Copper lancet pier fillet',[(s*.88,-.27,.38),(s*.88,-.27,1.70),(s*.80,-.27,1.90)],.038,'copper')
arch(f,0,0,0,.72,1.04,1.88,.46,'basalt',17,.23)
# Broken upper right masonry offsets and separately sculpted pointed crest.
for j,(x,z,w) in enumerate([(-1.05,2.33,.29),(-.97,2.57,.24),(-.80,2.82,.26),(-.62,3.04,.25),(.86,2.21,.33),(1.02,2.42,.28)]):
 f.rock('Broken arch stone spall',(x,.08,z),(w,.42,.34),'basalt',5,17+j)
base=[(-.22,-.29,2.92),(0,-.33,3.43),(.21,-.29,2.92),(.06,-.29,2.69),(0,-.29,2.61),(-.06,-.29,2.69)]
f.plate('Iron pointed arch crown',base,.12,'blackiron',.029)
f.plate('Forged copper crest',[(-.08,-.433,2.89),(0,-.433,3.18),(.08,-.433,2.89),(0,-.433,2.75)],.04,'copper',.015)
# Real linked hanging chain arcs: alternating interlocking oval links.
for k in range(14):
 t=k/13;x=-.62+1.24*t;z=2.36-.38*sin(t*pi)
 axis=(1,0,0) if k%2==0 else (0,1,0)
 f.ring('Sagging iron chain link',(x,-.10,z),axis,.057,.015,'blackiron',20,8)
for k in range(6):
 f.ring('Broken hanging chain link',(-.64,-.12,2.33-k*.105),(1,0,0) if k%2==0 else (0,1,0),.06,.017,'iron',20,8)
f.ring('Broken chain shackle',(-.64,-.12,1.60),(0,1,0),.10,.022,'copper',28,10)
for s in [-1,1]:
 for q in range(3):f.rock('Collapsed ashlar rubble',(s*(.74+q*.22),-.28+q*.13,.09+q*.04),(.27,.23,.18+q*.07),'basalt',6,310+q)
# ------------------- volcanic geology ----------------------------------
f=new('obsidian_pillar')
for i,(x,y,z,h,w) in enumerate([(-.38,.12,0,1.50,.42),(.24,.15,0,2.92,.52),(-.07,.28,0,2.24,.45),(.51,-.1,0,1.89,.38),(-.46,-.37,0,.83,.42),(.06,-.43,0,1.12,.43)]):
 o=f.rock('Longitudinal fractured obsidian',(x,y,h*.49),(w,w*.80,h),'obsidian',7,42+i)
 # Irregular branch paths are mapped onto the actual triangulated face,
 # following each local plane. Subtle seams taper and disappear into stone.
 N=7;v=[p.co.copy() for p in o.data.vertices]
 facet=min(range(N),key=lambda n:sum(v[k*N+n].y+v[k*N+(n+1)%N].y for k in range(4)))
 def surface(k,u,t):
  a=v[k*N+facet];b=v[k*N+(facet+1)%N];c=v[(k+1)*N+(facet+1)%N];d=v[(k+1)*N+facet]
  # Mesh quads triangulate on the face diagonal; remain flush.
  q=a+(b-a)*u+(d-a)*t if u+t<=1 else c+(d-c)*(1-u)+(b-c)*(1-t)
  n=(b-a).cross(d-a).normalized();n=n if n.dot(Vector((q.x-x,q.y-y,0)))>0 else -n
  return q+n*.005,(b-a).normalized()
 for k in range(3):
  for j in range(2 if k==1 else 1):
   start=[.24,.06,.14][k]+j*.18;end=[.89,.92,.76][k]
   verts=[];faces=[]
   for step in range(10):
    a=step/9;t=start+(end-start)*a
    u=.43+.13*sin(i*1.7+k*.82+a*5.8+j*2.4)+.045*sin(a*19.8+i)
    width=(.003+.009*sin(a*pi)**.65)*(.7 if j else 1)
    q,edge=surface(k,max(.12,min(.88,u)),t)
    verts.extend([tuple(q-edge*width),tuple(q+edge*width)])
   for q in range(9):faces.append((q*2,q*2+1,q*2+3,q*2+2))
   f.make('Intermittent weathered mineral fracture',verts,faces,'vein' if (i+k)%3==0 else 'ore',0,False)
 # Small uneven flakes break the broad base silhouette.
 for j in range(3):
  a=j*2.67+i;f.rock('Obsidian edge splinter',(x+cos(a)*w*.44,y+sin(a)*w*.40,.16+j*.055),(.18,.16,.32+j*.12),'obsidian',5,190+i*5+j)
for j in range(9):
 a=j*2.399;r=.58+.13*(j%2);f.rock('Sharp basalt talus',(cos(a)*r,sin(a)*r,.13),(.32,.25,.29),'basalt',6,90+j)
# Dense irregular coal boulder cluster, limited glow along a few actual cracks.
f=new('coal_boulder')
f.rock('Central weathered coke boulder',(0,.07,.43),(1.18,.87,.86),'slag',8,231)
for i,(x,y,z,w) in enumerate([(-.38,.19,.56,.66),(.39,.17,.35,.58),(-.27,-.36,.24,.54),(.37,-.33,.22,.48),(.09,.41,.23,.53),(-.53,-.03,.16,.37)]):
 f.rock('Fractured cinder boulder',(x,y,z),(w,w*.82,w*.72),'slag',6,300+i)
for i in range(7):
 a=i*2.399;f.rock('Cold clinker chips',(cos(a)*.61,sin(a)*.48,.10),(.24,.18,.19),'ember' if i==4 else 'coal',6,101+i)
# -------------------- bellows smelting furnace -------------------------
f=new('smelting_furnace');f.foundation(2.15,1.64,.20)
# Fully curved riveted vessel, layered bands with collar and fitted vents.
f.loft('Curved triple-walled cast crucible',[(0,0,.26,.58,.45),(0,0,.36,.74,.57),(0,0,.57,.81,.61),(0,0,.92,.85,.65),(0,0,1.26,.76,.58),(0,0,1.48,.62,.50),(0,0,1.56,.56,.42)],'iron',48,0,True)
for z,rx,ry in [(.37,.75,.58),(.64,.82,.63),(1.27,.78,.61),(1.52,.63,.51)]:
 f.loft('Crucible hot-rolled copper snap band',[(0,0,z-.035,rx*.985,ry*.985),(0,0,z-.020,rx,ry),(0,0,z+.020,rx,ry),(0,0,z+.035,rx*.985,ry*.985)],'copper',44,0,False)
 for j in range(12):
  a=j*2*pi/12;f.rivet('Crucible ring bolt',(rx*cos(a),ry*sin(a),z),(cos(a),sin(a),0),.028)
# Deep vent socket with genuine outer flange, hot inner grate.
vent=[(-.28,-.62,.65),(.29,-.62,.65),(.34,-.60,.84),(.28,-.60,1.16),(0,-.60,1.32),(-.28,-.60,1.16),(-.34,-.60,.84)]
f.plate('Forged heat vent socket',vent,.11,'blackiron',.03)
f.plate('Copper chamfered vent frame',[(-.24,-.70,.70),(.24,-.70,.70),(.28,-.69,.87),(.22,-.69,1.12),(0,-.69,1.23),(-.22,-.69,1.12),(-.28,-.69,.87)],.047,'copper',.022)
f.plate('Refractory glowing recess',[(-.165,-.747,.78),(.165,-.747,.78),(.19,-.747,.91),(.14,-.747,1.09),(0,-.747,1.14),(-.14,-.747,1.09),(-.19,-.747,.91)],.035,'fire',.012)
for j in range(5):
 x=(j-2)*.069
 f.rod('Forged curved vent cage rib',[(x,-.78,.79),(x,-.79,.95),(x,-.77,1.11-abs(x)*.26)],.023,'blackiron')
# Sculpted accordion bellows: shaped thick folds, end plates, piston
# articulation silhouette. It is not a smooth cone with decorative rings.
for j in range(7):
 z=1.56+j*.116;w=.73-j*.049;d=.52-j*.034
 sec=[(0,.02,z,w*.86,d*.90),(0,.02,z+.038,w,d),(0,.02,z+.070,w*.98,d*.98),(0,.02,z+.105,w*.74,d*.77)]
 f.loft('Individual forged bellows fold '+str(j),sec,'iron',12,.011,False,True)
 f.loft('Copper reinforced fold edge '+str(j),[(0,.02,z+.033,w*1.015,d*1.015),(0,.02,z+.053,w*1.015,d*1.015)],'copper',12,0,False,True)
f.block('Bellow end press plate',(0,.02,2.43),(1.01,.78,.13),'blackiron',.038,.008)
for s in [-1,1]:
 f.block('Crucible supporting pier basalt foot',(s*.86,.04,.24),(.44,.53,.31),'basalt',.035,.011)
 f.block('Heavy cast support rail',(s*.87,.04,1.18),(.17,.22,1.73),'iron',.032,.005)
 for z in [.43,1.18,1.96]:
  f.block('Worn brass pier collar',(s*.87,.04,z),(.26,.32,.13),'copper',.021,.004)
  for yy in [-.13,.13]:f.rivet('Reinforcement fastener',(s*.87,yy,z),(0,-1 if yy<0 else 1,0),.032)
 f.rod('Diagonal mechanical bellows support',[(s*.88,-.18,2.01),(s*.73,-.12,2.36),(s*.47,-.14,2.49)],.069,'blackiron',16)
 f.flange('Bellows pivot', (s*.45,-.18,2.49),(0,-1,0),.115,.06,'copper',6)
f.rod('Lever shaft',[(-.47,-.18,2.49),(.32,-.21,2.70),(.78,-.28,2.68)],.045,'iron',16)
f.flange('End of lever',(.78,-.28,2.68),(0,-1,0),.08,.05,'copper',5)
# ------------------- original coal cart -------------------------------
f=new('coal_cart')
# Four-sided open, curving plate shell: base, side walls and actual coal
# interior. Profile changes are sculpted instead of a solid cuboid box.
sections=[(-.61,.30,.42),(-.72,.36,.67),(-.83,.46,.94),(-.90,.51,1.16)]
vs=[];fs=[]
for x,y,z in sections:
 vs.extend([(-abs(x),-y,z),(abs(x),-y,z),(abs(x),y,z),(-abs(x),y,z)])
n=len(vs);vs.extend([(x*.93,y*.91,z+.065 if i<4 else z-.04) for i,(x,y,z) in enumerate(vs[:n])])
for k in range(len(sections)-1):
 for j in range(4):
  a=k*4+j;b=k*4+(j+1)%4;fs.extend([(a,b,b+4,a+4),(a+n,a+4+n,b+4+n,b+n)])
fs.extend([(0,3,2,1),(n,n+1,n+2,n+3)])
for j in range(4):
 a=n-4+j;b=n-4+(j+1)%4;fs.append((a,a+n,b+n,b))
f.make('Riveted cast coal cart open basin',vs,fs,'iron',.025,False)
for s in [-1,1]:
 # Sculpt sweeping side cheek reinforcement as a shaped rising arc.
 pts=[(-.83,s*.46,.79),(-.65,s*.49,.89),(-.35,s*.51,.91),(.02,s*.50,.89),(.39,s*.49,.96),(.70,s*.49,1.04),(.86,s*.50,1.075)]
 f.sweep('Curved flat forged copper side strap',pts,[(.023,.057)]*len(pts),'copper',12)
 for x,y,z in pts[1::2]:f.rivet('Side strap peened fastener',(x,y+s*.025,z),(0,s,0),.023,'brass')
 for x in [-.7,-.25,.25,.7]:
  f.rivet('Cart side peened plate bolt',(x,s*.44,.68),(0,s,0),.032)
 f.rod('Cart upper rolled rim',[(-.90,s*.51,1.16),(-.45,s*.51,1.16),(0,s*.51,1.16),(.45,s*.51,1.16),(.90,s*.51,1.16)],.042,'copper')
for x in [-.90,.90]:
 f.rod('Cart end rolled rim',[(x,-.51,1.16),(x,-.20,1.16),(x,.20,1.16),(x,.51,1.16)],.042,'copper')
f.block('Heavy cart undercarriage',(0,0,.38),(1.64,.62,.16),'blackiron',.027,.009)
for x in [-.52,.52]:
 f.rod('Iron cart axle',[(x,-.65,.31),(x,.65,.31)],.071,'blackiron',18)
 for s in [-1,1]:
  p=Vector((x,s*.50,.32));f.ring('Rolled iron wheel tire',p,(0,1,0),.285,.047,'blackiron',42,12)
  f.ring('Copper wheel rim fillet',(x,s*.552,.32),(0,1,0),.281,.022,'copper',42,10)
  for j in range(8):
   a=j*2*pi/8;end=Vector((x+.244*cos(a),s*.50,.32+.244*sin(a)))
   f.sweep('Forged tapered cart wheel spoke',[p,p.lerp(end,.52),end],[.036,.024,.035],'iron',12)
  f.flange('Cart wheel hub collar',(x,s*.57,.32),(0,s,0),.104,.09,'copper',6)
for i in range(27):
 a=i*2.399;r=(.02+.36*sqrt(i/27));x=cos(a)*r*1.9;y=sin(a)*r;z=.98+.11*(.5+.5*sin(i*2.2))+.12*(1-r/.39)
 f.rock('Jagged coke load',(x,y,z),(.23+.09*(i%3),.17+.05*(i%2),.21+.04*(i%3)),'coal' if i!=16 else 'ember',6,640+i)
f.rod('Cart hand drawbar',[(-.79,0,.40),(-1.03,0,.34),(-1.27,0,.25)],.055,'iron',16)
f.ring('Cart towing eye',(-1.34,0,.25),(0,0,1),.10,.03,'copper',28,12)
# The other six landmark categories are built below.
# -------------------- coolant pipework --------------------------------
f=new('pipework')
for s in [-1,1]:
 f.block('Engineered basalt pipe footing',(s*.65,0,.10),(.72,.70,.20),'basalt',.036,.016)
 column_bricks(f,s*.65,0,1,.46,.49,.32,.20)
 # Hollow pipe flanges are layered hardware, with exposed bolts.
 f.flange('Pipe assembly foot flange',(s*.65,0,.57),(0,0,1),.25,.11,'copper',8)
# Continuous swept upper pipe with modeled bend transitions.
points=[(-.65,0,.59),(-.65,0,1.84),(-.63,0,2.08),(-.55,0,2.27),(-.40,0,2.40),(-.20,0,2.46),(.18,0,2.46),(.38,0,2.40),(.55,0,2.27),(.63,0,2.08),(.65,0,1.84),(.65,0,.59)]
f.rod('Main coolant swept U conduit',points,.188,'blackiron',28)
for s in [-1,1]:
 for z in [.91,1.70,2.03]:f.flange('Main conduit polished flange',(s*.65,0,z),(0,0,1),.236,.09,'copper',8)
# Secondary horizontal manifold and raised bracing.
f.rod('Secondary valve manifold',[(-.65,0,1.04),(-.53,-.17,1.04),(-.38,-.27,1.04),(.41,-.27,1.04),(.60,-.27,1.04),(.76,-.16,.98),(.84,-.10,.83),(.84,-.10,.48)],.129,'iron',24)
for x in [-.32,.31,.59]:f.flange('Manifold union flange',(x,-.27,1.04),(1,0,0),.184,.076,'copper',8)
f.valve('Main cooling shutoff wheel',(0,-.48,1.11),(0,-1,0),.31)
for s in [-1,1]:
 f.block('Pipe support strut',(s*.39,.16,.94),(.10,.10,1.12),'iron',.018,.006)
 f.rod('Triangular brace',[(s*.39,.16,.48),(0,.16,1.71)],.064,'blackiron')
f.block('Cast cross-brace',(0,.15,1.72),(1.27,.15,.15),'iron',.027,.005)
for x in [-.52,-.24,.24,.52]:
 f.rivet('Crossbeam rivet',(x,.065,1.72),(0,-1,0),.033)
# Side pressure gauge: real raised glassless bezel, dark face and small needle.
f.rod('Gauge riser',[(.58,.03,1.30),(.88,.03,1.42),(.88,.03,1.90)],.082,'copper',20)
f.flange('Gauge bezel',(.88,-.02,1.95),(0,-1,0),.205,.084,'brass',10)
f.sweep('Gauge recessed circular dial',[(.88,-.078,1.95),(.88,-.092,1.95)],[.151,.151],'blackiron',32)
for j in range(11):
 a=(-.85+j*.17)*pi;f.rod('Gauge painted metal tick',[anglept(.88,1.95,.126,a,-.10),anglept(.88,1.95,.149,a,-.102)],.009,'copper',8)
f.rod('Gauge forged pointer',[(.88,-.115,1.95),(.97,-.119,2.04)],.016,'brass',9);f.rivet('Gauge center pin',(.88,-.12,1.95),(0,-1,0),.035)
# ---------------- basalt columns: a low, broad angular geological group --
f=new('basalt_columns')
for i,(x,y,h,w) in enumerate([(-.59,.11,.83,.46),(-.26,.27,1.23,.54),(.13,.25,1.49,.52),(.48,.10,.96,.46),(-.39,-.28,.52,.40),(.04,-.25,.72,.49),(.40,-.32,.43,.39)]):
 f.rock('Fine striated prismatic column',(x,y,h*.49),(w,w*.83,h),'basalt',6,800+i)
 for j in range(2):
  u=x+(-.09+j*.18);v=y-w*.36
  f.rod('Weathered mineral cleavage line',[(u,v,.13*h),(u+.014,v-.015,.38*h),(u-.022,v,.66*h)],.013,'basalt_edge',8)
for i in range(7):
 a=i*2.399;r=.6+.15*(i%2);f.rock('Split basalt foot fragments',(cos(a)*r,sin(a)*r*.72,.09),(.23,.21,.19),'basalt',6,921+i)
# ------------------- slag heap -----------------------------------------
f=new('slag_heap')
for i,(x,y,z,w,d,h) in enumerate([(-.15,.08,.18,.69,.63,.38),(.30,.10,.17,.60,.49,.35),(-.39,-.16,.12,.55,.53,.29),(.02,-.34,.12,.49,.35,.27),(.35,-.25,.10,.47,.35,.22),(-.48,.23,.12,.38,.35,.24),(.13,.38,.14,.46,.36,.27)]):
 f.rock('Angular cooled slag mass',(x,y,z),(w,d,h),'slag',7,434+i)
for i in range(16):
 a=i*2.399;r=.30+.18*(i%3);x=cos(a)*r;y=sin(a)*r*.73
 f.rock('Broken clinker',(x,y,.07+.05*(i%3)),(.149+.045*(i%3),.15,.13+.05*(i%2)),'ember' if i in (3,9,13) else 'coal',6,149+i)
# Partial collapsed foundry hardware embedded in debris.
f.rod('Broken copper outlet pipe',[(-.49,-.20,.17),(-.25,-.22,.20),(.02,-.16,.24),(.22,.02,.20)],.082,'copper',18)
f.flange('Fractured pipe flange',(.23,.02,.20),(1,.5,0),.123,.066,'iron',5)
f.plate('Shattered hot iron strip',[(-.38,.34,.15),(-.10,.33,.16),(.19,.33,.16),(.28,.33,.22),(.12,.34,.26),(-.31,.34,.26)],.075,'iron',.017)
# ----------------- chimney assembly -------------------------------------
f=new('chimney');f.foundation(1.92,1.48,.20)
# Staggered tapering brick stack with continuous inner flue and actual
# dark opening: no solid cylinder or glowing flat cap.
for j in range(13):
 z=.33+j*.176;radius=.45-.012*j
 N=10
 for k in range(N):
  a=(k+(j%2)*.5)*2*pi/N;a0=a-.30;a1=a+.30
  vs=[]
  for zz in [z-.084,z+.084]:
   for rr in [radius-.16,radius]:
    for t in [a0,a1]:vs.append((rr*cos(t),rr*sin(t),zz))
  f.make('Tapered refractory chimney masonry',vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],'firebrick_ash' if (j+k)%5==0 else 'firebrick',.014)
for z,r in [(.64,.465),(1.47,.405),(2.32,.339)]:
 f.flange('Chimney iron reinforcement band',(0,0,z),(0,0,1),r,.075,'blackiron',8)
f.loft('Swept forged top chimney jacket',[(0,0,2.31,.36,.36),(0,0,2.53,.344,.344),(0,0,2.92,.32,.32),(0,0,3.02,.36,.36),(0,0,3.08,.38,.38)],'iron',36,0,False)
f.loft('Chimney rolled hollow rim',[(0,0,3.02,.38,.38),(0,0,3.11,.43,.43),(0,0,3.15,.42,.42),(0,0,3.14,.27,.27),(0,0,3.01,.27,.27)],'copper',40,0,False)
# Auxiliary shorter exhausts attached by realistic bent manifold.
for i,(x,y,h,r) in enumerate([(.54,.29,2.13,.14),(-.53,.28,1.72,.13)]):
 f.loft('Auxiliary flue',[(x,y,.32,r*1.2,r*1.2),(x,y,.94,r,r),(x,y,h-.09,r*.86,r*.86),(x,y,h,r,r)],'blackiron',28,0,False)
 f.loft('Hollow rolled secondary flue cap',[(x,y,h-.04,r,r),(x,y,h+.055,r*1.23,r*1.23),(x,y,h+.07,r*1.2,r*1.2),(x,y,h+.07,r*.72,r*.72),(x,y,h-.04,r*.72,r*.72)],'copper',28,0,False)
 for z in [.63,1.24]:f.flange('Flue riveted bracket',(x,y,z),(0,0,1),r*1.3,.06,'copper',6)
 f.rod('Curved exhaust manifold',[(x,y,.75),(x*.80,.02,.77),(x*.52,-.03,.87),(x*.29,0,1.02)],r*.67,'iron',20)
# Bent metal hood around a small brick firebox at stack foot.
for s in [-1,1]:
 column_bricks(f,s*.44,-.40,1,.31,.38,.48,.28)
arch(f,0,-.43,.28,.25,.42,.42,.30,'basalt',9,.06)
f.block('Recessed hot furnace window',(0,-.19,.61),(.48,.11,.39),'fire',.019,.006)
for x in [-.16,-.08,0,.08,.16]:f.rod('Chimney base protective grille',[(x,-.61,.40),(x,-.61,.79)],.021,'blackiron')
# -------------------- crumbling foundry wall ---------------------------
f=new('foundry_wall')
f.block('Ruin wall footing',(0,0,.12),(2.37,.79,.24),'basalt',.042,.016)
for j,n in enumerate([6,6,5,4,3]):
 for k in range(n):
  x=-1.01+k*.34+(j%2)*.10;z=.30+j*.23
  f.block('Weathered staggered wall masonry',(x,.02,z),(.327,.43,.216),'firebrick_ash' if (j+k)%3==0 else 'basalt' if (j+k)%5==0 else 'firebrick',.023,.013)
for j,(x,z) in enumerate([(-.89,1.47),(-.59,1.47),(-.27,1.36),(.13,1.23)]):
 f.rock('Broken upper stone wall coping',(x,0,z),(.39,.51,.25),'basalt',5,694+j)
# Damaged horizontal conduit sits in front of the masonry, with genuine
# bent elbows and disconnected end exposed. Supports retain the old motif.
pts=[(-1.06,-.35,.49),(-.52,-.35,.49),(-.28,-.35,.56),(-.12,-.35,.72),(.06,-.35,.81),(.58,-.35,.81),(.81,-.35,.94)]
f.rod('Damaged curved wall conduit',pts,.097,'iron',22)
for x,z in [(-.83,.49),(-.42,.51),(.27,.81),(.57,.81)]:
 f.flange('Foundry wall pipe union',(x,-.35,z),(1,0,0),.14,.06,'copper',6)
for i in range(6):
 x=-.88+i*.35;f.rock('Spalled wall rubble',(x,-.43+.07*sin(i),.09+.045*(i%2)),(.28,.25,.23),'basalt',6,630+i)
# ------------------- ember monolith -------------------------------------
f=new('ember_monolith');f.foundation(1.33,1.08,.20)
# Three sculpted, converging jagged basalt masses. The central ember chamber
# remains genuinely visible through a dark open sculptural crevice.
for i,(x,y,h,w,d) in enumerate([(-.27,.04,2.05,.52,.53),(.27,.09,2.65,.54,.52),(.04,.23,2.97,.39,.41)]):
 f.rock('Sculpted flame-split volcanic monument',(x,y,h*.49+.20),(w,d,h),'obsidian',7,180+i)
# Original flame-shaped relief language: sculpted longitudinal fins
# curve across each pillar and terminate in sharp, non-emissive silhouettes.
for s in [-1,1]:
 p=[(s*.36,-.31,.38),(s*.53,-.28,.74),(s*.39,-.30,1.28),(s*.16,-.32,1.84),(s*.25,-.23,2.16),(s*.34,-.19,2.45),(s*.28,-.16,2.66),(s*.12,-.19,2.30),(s*.02,-.26,1.84),(s*.20,-.38,1.11),(s*.27,-.39,.72)]
 f.plate('Forged flame silhouette fin',p,.10,'blackiron',.022)
 f.rod('Copper crescent-shaped memorial edge',p[1:7],.022,'copper')
# Actual continuous glowing fissure, tapering from a nest of warm coal at
# the monument's foot. Flames share the same base and rise inside the slit.
f.embers(0,-.12,.28,.9)
for i in range(4):
 x=-.11+.068*i;z=.32;h=[.55,.98,.77,.43][i]
 f.loft('Continuous ember flame in the crevice',[(x,-.17,z,.067,.047),(x,-.17,z+h*.19,.085,.039),(x+.027*sin(i),-.18,z+h*.41,.050,.031),(x-.014*sin(i+1),-.19,z+h*.65,.035,.025),(x+.025,-.14,z+h*.86,.016,.013),(x+.047*sin(i),-.14,z+h,.004,.004)],'fire_hot' if i%2 else 'fire',22)
halo=[(.59*cos(a),.12,2.15+.59*sin(a)) for a in [(-.12+j*4.65/32) for j in range(33)]]
f.sweep('Broken slender crescent memorial halo',halo,[(.036,.052)]*len(halo),'copper',10)
for p in (halo[0],halo[-1]):f.rivet('Damaged memorial ring cap',p,(0,1,0),.047,'iron')
for j in range(5):
 a=j*2.399;f.rock('Obsidian monument splinters',(cos(a)*.61,sin(a)*.45,.14),(.31,.24,.29),'basalt',6,835+j)
# ------------------- low traversable detail ------------------------------
f=new('foundry_cover_0')
for j in range(6):
 a=j*2.399;r=.17+.12*(j%3);f.rock('Cold cinder fragments',(cos(a)*r,sin(a)*r,.06),(.15,.13,.14),'slag',5,501+j)
f=new('foundry_cover_1')
for j in range(4):
 f.block('Broken firebrick fragments',(-.29+j*.18,.13*sin(j),.041),(.165,.13,.082),'firebrick_ash' if j%2 else 'firebrick',.015,.009,.5*j)
f=new('foundry_cover_2')
f.rock('Clinker fragment',(-.12,.04,.08),(.30,.27,.19),'slag',6,710)
f.rock('Ember shard',(.16,.01,.05),(.19,.15,.10),'ember',5,711)
f.rock('Blackened ash splinter',(.04,-.16,.04),(.17,.14,.09),'coal',5,712)
f=new('foundry_cover_3')
f.block('Discarded iron floor grate',(0,0,.046),(.63,.39,.092),'blackiron',.021,.005)
for j in range(5):
 f.block('Forged grate slat',(-.22+j*.11,0,.104),(.035,.34,.036),'copper',.008,.002)
f=new('foundry_cover_4')
for x,h in [(-.21,.16),(.05,.24),(.26,.12)]:
 f.rod('Broken bolt stub',[(x,0,0),(x,0,h)],.045,'blackiron',12)
 f.flange('Loose flange collar',(x,0,h),(0,0,1),.077,.035,'copper',4)
f=new('foundry_cover_5')
f.rod('Broken curved duct segment',[(-.30,-.11,.065),(-.09,-.11,.065),(.11,-.025,.09),(.29,.12,.09)],.061,'iron',12)
f.flange('Discarded pipe union',(.29,.12,.09),(1,.8,0),.085,.05,'copper',5)
f.rock('Small clinkers below remnant',(.04,.15,.04),(.18,.14,.10),'slag',5,601)
# ------------------- gallery and native source ------------------------------
for i,(key,f) in enumerate(forge.items()):
 print('Module',key,len(f.root.children),'bounds',f.normalize(),flush=True)
 f.root.location=((i%4-1.5)*4.4,(i//4-2)*4.7,0)
# Studio scene: real geometry and painted surfaces, natural render, no artwork
# from the external concept proper is pasted onto the objects.
def lamp(name,pos,color,w,size):
 d=bpy.data.lights.new(name,'AREA');d.color=color;d.energy=w;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=pos;o.rotation_euler=(-o.location+Vector((0,0,1))).to_track_quat('-Z','Y').to_euler()
lamp('Copper warm studio key',(-6,-9,12),(1,.82,.65),2200,7)
lamp('Cold steel rim',(8,-2,8),(.64,.81,1),1750,5)
lamp('Quiet front bounce',(0,-6,5),(.78,.85,1),650,5)
lamp('Warm rear rim',(1,8,10),(1,.55,.28),1800,6)
world=bpy.data.worlds.new('Smoky slate studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.04,.045,.06,1);world.node_tree.nodes['Background'].inputs[1].default_value=.55;scene.world=world
camd=bpy.data.cameras.new('Native art review');cam=bpy.data.objects.new('Native art review',camd);scene.collection.objects.link(cam);scene.camera=cam
cam.location=(10,-19,15);cam.rotation_euler=(Vector((0,0,1.2))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=23
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=False;scene.render.resolution_x=1040;scene.render.resolution_y=790;scene.render.resolution_percentage=100
bpy.ops.wm.save_as_mainfile(filepath=native,compress=True)
if out=='native-only':sys.exit(0)
from export_foundry import export_gallery
export_gallery({k:f.root for k,f in forge.items()},out)
