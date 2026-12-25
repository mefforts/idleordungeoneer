"""Original headwear refinement on the same Oathbound skeleton. Sculpted hood
pattern and individually forged open-faced helms, with genuinely raised seams,
edge rolls, layered plates, rivets, crown forms and quiet engraved motifs."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from core import *
rest()
slot='headgear'
erase(lambda o:o.get('slot')=='headgear' or o.get('equip_slot')=='headgear')
hood=mat('Wayfarer • deep oxblood woven cloth',(.105,.035,.027),.88,vertex=True)
lining=mat('Wayfarer • warm charcoal inner cloth',(.035,.025,.023),.91)
seam=mat('Wayfarer • chestnut leather binding',(.105,.047,.025),.77)
thread=mat('Wayfarer • faded flax cloth stitch',(.27,.149,.073),.91)
iron=bpy.data.materials['Iron'];blackiron=bpy.data.materials['Blackiron'];brass=bpy.data.materials['Brass'];silver=bpy.data.materials['Silver'];soul=bpy.data.materials['soul'];leather=bpy.data.materials['Darkleather']
def obj(name,vs,fs,mt,kit,uv=None,colors=None,closed=True):
 return mesh(name,vs,fs,mt,kit,slot,'head',uv,colors,closed=closed)
def wrap(angle,c,w):
 return gauss((angle-c+pi)%(2*pi)-pi,0,w)
def hoodpoint(a,t,folds=True):
 # Aperture follows the forehead, cheekbones, jaw and chin, not an
 # oversized sphere. Tailored cloth pouches behind the skull and gathers
 # at the nape. The cut curves project from the face near the raised brow.
 rr=hermite([.091,.110,.123,.124,.101,.062,.002],t)
 rz=hermite([.116,.141,.152,.150,.132,.083,.003],t)
 cy=hermite([-.071,-.043,.009,.064,.112,.148,.155],t)
 cz=hermite([1.661,1.665,1.666,1.668,1.666,1.665,1.664],t)
 x=sin(a)*rr;z=cz+cos(a)*rz
 cy+=.024*(1-cos(a))*(1-t)**2 # face opening pulls back at the throat
 z+=.025*wrap(a,0,.43)*gauss(t,.62,.17);cy+=.019*wrap(a,0,.43)*gauss(t,.68,.18)
 x*=1+.075*gauss(a,pi*.61,.42)*(1-t)*sin(pi*t)
 if folds:
  # Broad emerging drape channels + localized compressed valleys at brow,
  # ear and nape. Raised cloth ridges vary their amplitude and termination.
  d=0
  for center,amp,w,shift in [(.19,.006,.115,.23),(.56,-.009,.10,-.17),(1.00,.009,.15,.10),(1.48,-.007,.105,-.12),(1.96,.009,.17,.28),(2.45,-.008,.12,.18),(3.20,.005,.15,-.10),(3.76,.007,.13,-.14),(4.28,-.008,.11,.22),(4.79,.011,.18,-.11),(5.35,-.010,.13,-.15),(5.83,.006,.115,.12)]:
   d+=1.35*amp*wrap(a,center+shift*t,w)*sin(pi*min(.99,t+.10))*(1-.55*t)
  x+=sin(a)*d;z+=cos(a)*d
  x+=.004*sin(t*pi)*sin(a*2.8);z+=.005*sin(t*pi)*sin(a*2.2+.5)
 return Vector((x,cy,z))
def hoodcolor(a,t,p):
 mott=.84+.10*sin(a*5.3+.9*sin(t*15))+.055*sin(t*33+a*11)+.05*cos(a*21+t*35)
 # directional woven pigment, shade deep folds and light weathered edges
 n=.86+.14*sin(a*77+t*130)*sin(a*93-t*113)
 edge=.12*gauss(t,.045,.052);base=np.array((.15,.043,.031))*mott*n+np.array((edge*.13,edge*.075,edge*.045))
 return (*np.clip(base,.01,.93),1)
N=108;M=63;vs=[];fs=[];uv=[];pig=[];mats=[]
for side in (-1,1):
 for j in range(M+1):
  t=j/M
  for i in range(N):
   a=2*pi*i/N;p=hoodpoint(a,t)
   p+=side*.0026*Vector((sin(a),0,cos(a)))
   vs.append(tuple(p));uv.append((i/N,t));pig.append(hoodcolor(a,t,p) if side==1 else (.035,.025,.023,1))
stride=N*(M+1)
for s in (0,1):
 for j in range(M):
  for i in range(N):
   a=s*stride+j*N+i;b=s*stride+j*N+(i+1)%N;face=(a,b,b+N,a+N);fs.append(face if s else face[::-1]);mats.append(s^1)
 for i in range(N):
  a=s*stride+M*N+i;b=s*stride+M*N+(i+1)%N
  # little sewn termination cap (nonzero radius to avoid a singularity)
  if i>=2:fs.append((s*stride+M*N,a,b));mats.append(s^1)
for i in range(N):
 a=i;b=(i+1)%N;fs.append((a,a+stride,b+stride,b));mats.append(1)
ob=obj('Wayfarer hood • draped double-layer wool sculpt',vs,fs,hood,'wayfarer',uv,pig);ob.data.materials.append(lining)
for q,m in zip(ob.data.polygons,mats):q.material_index=m
# continuous raised hand-stitched rolled edge around the face opening.
pts=[hoodpoint(2*pi*i/88,0)+Vector((0,-.001,0)) for i in range(89)]
pathmesh('Wayfarer hood • fitted rolled leather aperture',pts,[.006 if i<22 or i>66 else .0043 for i in range(89)],[.0042]*89,seam,'wayfarer',slot,'head',steps=176,n=12,normal=(0,-1,0))
for i in range(52):
 a=(i+.50)/52*2*pi;p=hoodpoint(a,.040)+Vector((0,-.003,0));q=hoodpoint(a+.016,.065)+Vector((0,-.001,0))
 pathmesh('Wayfarer hood • cross stitch in the aperture '+str(i),[p,p.lerp(q,.5)+Vector((0,-.001,0)),q],[.0015,.0016,.001],[.0012]*3,thread,'wayfarer',slot,'head',steps=7,n=6)
for a,label in [(0,'crown'),(1.50,'left gore'),(4.72,'right gore')]:
 pts=[hoodpoint(a+.08*sin(pi*t),t)+Vector((sin(a)*.003,0,cos(a)*.003)) for t in np.linspace(.05,.95,33)]
 pathmesh('Wayfarer hood • raised '+label+' panel seam',pts,[.0023]*33,[.0015]*33,seam,'wayfarer',slot,'head',steps=76,n=10,normal=(0,-1,0))
 for j in range(13):
  t=.09+.057*j;p=hoodpoint(a-.025,t);q=hoodpoint(a+.025,t+.015);p+=.003*Vector((sin(a),0,cos(a)));q+=.003*Vector((sin(a),0,cos(a)))
  pathmesh('Wayfarer hood • worn '+label+' running stitch '+str(j),[p,p.lerp(q,.5),q],[.0011]*3,[.0008]*3,thread,'wayfarer',slot,'head',steps=5,n=6)
# Tiny asymmetric brass fastening at the right cheek and leather cinch tabs
# seated into the cloth. The closure has actual layered material thickness.
for q in (-1,1):
 a=q*1.99;P=hoodpoint(a,.028);P.y-=.007
 ellipsoid('Wayfarer hood • low-profile cinch fastening',P,(.010,.004,.013),brass,'wayfarer',slot,'head',seg=20,rows=12)
 pts=[P+Vector((0,.004,0)),P+Vector((q*.011,.027,-.019)),P+Vector((q*.009,.051,-.035))]
 pathmesh('Wayfarer hood • stitched cinch tab',pts,[.009,.010,.007],[.0025]*3,seam,'wayfarer',slot,'head',steps=27,n=12)

# A tailored hood uses its own forehead fringe. This is separate weighted
# geometry cut to fit the aperture; the full bareheaded hairstyle remains
# hidden, avoiding intersecting the top of the hood.
hair=bpy.data.materials['Oathbound • charcoal ink hair, directional lacquer']
for label,pts,ws,ds,light in [
 ('swept dominant',[(-.055,-.031,1.770),(-.043,-.068,1.742),(-.018,-.080,1.719),(.010,-.080,1.693)],[.021,.024,.015,.001],[.007,.009,.005,.0007],False),
 ('silvery forelock',[(-.023,-.027,1.774),(-.020,-.070,1.748),(-.033,-.081,1.724),(-.051,-.073,1.702)],[.014,.015,.010,.0008],[.006,.007,.004,.0007],True),
 ('inner swept fringe',[(.007,-.031,1.773),(.027,-.066,1.742),(.045,-.072,1.713),(.059,-.051,1.687)],[.014,.019,.012,.0007],[.006,.007,.004,.0006],False),
 ('right temple',[(.049,-.015,1.761),(.071,-.040,1.716),(.078,-.046,1.665),(.078,-.026,1.627)],[.014,.014,.008,.001],[.007,.008,.004,.0007],False),
 ('left temple',[(-.056,-.017,1.760),(-.073,-.037,1.716),(-.080,-.037,1.663),(-.075,-.022,1.625)],[.013,.014,.007,.0006],[.006,.007,.004,.0007],False),
 ]:
 o=pathmesh('Wayfarer hood • fitted '+label,pts,ws,ds,hair,'wayfarer',slot,'head',steps=47,n=18,normal=(0,-1,0))
 ca=o.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');o.data.color_attributes.active_color=ca
 for i,v in enumerate(o.data.vertices):
  t=min(1,i/(47*18));angle=(i%18)/18*2*pi;hl=.54+.55*gauss(angle,pi*.49,.48)+.16*sin(angle*3+.7*sin(t*12))
  base=np.array((.26,.30,.33) if light else (.026,.036,.048));c=np.clip(hl*base,.005,.95);ca.data[i].color=(*c,1)
# Small tapered antique ring tucked under the ear on the left side.
pts=[(-.083+.010*cos(a),-.001,1.581+.012*sin(a)) for a in np.linspace(0,2*pi,28)]
pathmesh('Wayfarer hood • antique moon earring',pts,[.0018]*28,[.0016]*28,brass,'wayfarer',slot,'head',steps=42,n=10,normal=(0,-1,0))

# An open-faced guard is built around the actual skull. Lower rim varies
# with brow, ear and nape anatomy; pronounced earned-metal bevels are part
# of the mesh, not painted lines. Oathbound and Riftwarden remain distinct.
def helm(a,t,variant):
 rift=variant=='riftwarden';rf=hermite([1,1.015,.99,.86,.63,.32,.007],t)
 # Human brow/ear/nape. The brow clears the eyes at 1.684.
 bottom=1.650+.054*cos(a)+.012*cos(2*a)
 bottom+=.022*wrap(a,0,.30) if not rift else .016*wrap(a,0,.55)
 crown=1.843+(.019 if rift else 0)
 z=mix(bottom,crown,sin(t*pi/2))
 radius_x=(.107 if not rift else .111)*rf
 radius_y=(.112 if not rift else .116)*rf
 y=.024-.012*t-radius_y*cos(a);x=radius_x*sin(a)
 # Forged embossed crown flutes with discrete width and intentional broad
 # raised meridians. The Rift's facets lean backward along the head.
 relief=0
 for c,amp,w,shift in [(0,.006,.13,0),(.61,.0035,.13,.11),(1.26,.004,.15,.13),(2.05,.0025,.13,.12),(3.14,.004,.14,0),(4.23,.0025,.14,-.12),(5.02,.004,.15,-.13),(5.67,.0035,.13,-.11)]:
  relief+=amp*wrap(a,c+shift*t,w)*sin(pi*min(1,t+.12))*(1-.5*t)
 if rift:relief+=.003*sin(a*6)**2*sin(pi*t)
 x+=relief*sin(a);y-=relief*cos(a);z+=.002*sin(a*4)*sin(pi*t)
 return Vector((x,y,z))
def shell_helmet(kit):
 rift=kit=='riftwarden';mt=blackiron if rift else iron;trim=silver if rift else brass
 N=100;M=55;vs=[];fs=[];uv=[];mats=[]
 for side in (-1,1):
  for j in range(M+1):
   t=j/M
   for i in range(N):
    a=2*pi*i/N;p=helm(a,t,kit);p+=side*.002*Vector((sin(a),-cos(a),.22*sin(t*pi/2)))
    vs.append(tuple(p));uv.append((i/N,t))
 stride=N*(M+1)
 for s in (0,1):
  for j in range(M):
   for i in range(N):
    a=s*stride+j*N+i;b=s*stride+j*N+(i+1)%N;f=(a,b,b+N,a+N);fs.append(f if s==1 else f[::-1]);mats.append(0 if s==1 else 1)
  fs.append(tuple(s*stride+M*N+i for i in (range(N) if s else reversed(range(N)))));mats.append(0 if s==1 else 1)
 for i in range(N):
  a=i;b=(i+1)%N;fs.append((a,b,b+stride,a+stride));mats.append(2)
 ob=obj(kit+' helm • anatomically contoured forged shell',vs,fs,mt,kit,uv);ob.data.materials.append(leather);ob.data.materials.append(trim)
 for p,m in zip(ob.data.polygons,mats):p.material_index=m
 # Wide, slightly angular perimeter flange seats into the rim. Actual rolled
 # edge and double incised bevel line read under sidelight.
 pts=[helm(a,0,kit)+.003*Vector((sin(a),-cos(a),0)) for a in np.linspace(0,2*pi,101)]
 pathmesh(kit+' helm • hammered perimeter flange',pts,[.010]*101,[.004]*101,mt,kit,slot,'head',steps=190,n=16,normal=(0,0,1))
 pts=[helm(a,.037,kit)+.006*Vector((sin(a),-cos(a),0)) for a in np.linspace(0,2*pi,101)]
 pathmesh(kit+' helm • rolled metal brow edge',pts,[.0038]*101,[.003]*101,trim,kit,slot,'head',steps=190,n=12,normal=(0,0,1))
 # Structural spine and two forehead ribs following actual crown shell.
 for a,tag in [(0,'central ridge'),(.58,'left panel rib'),(-.58,'right panel rib')]:
  pts=[helm(a,t,kit)+.004*Vector((sin(a),-cos(a),.35)) for t in np.linspace(.09,.91,42)]
  widths=[(.010 if a==0 else .0037)*(sin(pi*i/41)*.6+.5) for i in range(42)]
  pathmesh(kit+' helm • forged '+tag,pts,widths,[.004 if a==0 else .0023]*42,trim,kit,slot,'head',steps=82,n=14,normal=(0,-1,0))
 # Formed cheek guards. Multi-section anatomy includes an outward bevel,
 # medial cutaway to preserve the open face, and thickened earpiece.
 for q in (-1,1):
  xx=[.081,.112,.122,.112,.087,.071,.073];yy=[-.061,-.035,.013,.052,.042,-.029,-.054];zz=[1.685,1.681,1.658,1.607,1.570,1.586,1.624]
  outline=[Vector((q*x,y,z)) for x,y,z in zip(xx,yy,zz)]
  center=Vector((q*.106,-.002,1.635));nv=[];nf=[];uv=[];mats=[];N=7
  for layer in (-1,1):
   for k in range(7):
    t=k/6
    for j in range(N):
     p=center.lerp(outline[j],t);p.x+=q*(.006*sin(pi*t)+layer*.003);nv.append(tuple(p));uv.append((j/N,t))
  stride=N*7
  for s in (0,1):
   for k in range(6):
    for j in range(N):
     a=s*stride+k*N+j;b=s*stride+k*N+(j+1)%N;nf.append((a,b,b+N,a+N));mats.append(0 if s else 1)
  for j in range(N):
   a=stride-N+j;b=stride-N+(j+1)%N;nf.append((a,b,b+stride,a+stride));mats.append(2)
  ob=obj(kit+' helm • shaped articulated cheek plate '+str(q),nv,nf,mt,kit,uv);ob.data.materials.append(leather);ob.data.materials.append(trim)
  for poly,m in zip(ob.data.polygons,mats):poly.material_index=m
  pts=[p+Vector((q*.004,0,0)) for p in outline+[outline[0]]]
  pathmesh(kit+' helm • cheek rolled edge '+str(q),pts,[.0032]*8,[.0024]*8,trim,kit,slot,'head',steps=66,n=12,normal=(q,0,0))
  # Two rivets mounting a hinge with actual layered metal and padded leather.
  for z,y in [(1.663,.025),(1.631,.043)]:
   ellipsoid(kit+' helm • cheek pivot rivet '+str(q),(q*.123,y,z),(.006,.006,.006),trim,kit,slot,'head',seg=18,rows=10)
  for j in range(3):
   a=.99+j*.16;P=helm(q*a,.26,kit)+Vector((q*.006,0,0));ellipsoid(kit+' helm • crown retaining pin '+str(q)+'.'+str(j),P,(.005,.0045,.005),trim,kit,slot,'head',seg=16,rows=10)
  if rift:
   # Dark arcane fins have curved, swept taper, measured against the helm
   # crown. Their broad forged base transitions to a silver honed edge.
   base=Vector((q*.101,.035,1.697));tip=Vector((q*.145,.066,1.847))
   p=[base,base.lerp(tip,.30)+Vector((q*.015,-.002,0)),base.lerp(tip,.66)+Vector((q*.017,.006,0)),tip]
   pathmesh('Riftwarden helm • swept soulsteel fin '+str(q),p,[.024,.030,.018,.0015],[.006,.008,.005,.001],blackiron,kit,slot,'head',steps=54,n=24,normal=(1 if q>0 else -1,0,0))
   pts=[p[0]+Vector((q*.007,-.016,0)),p[1]+Vector((q*.007,-.022,0)),p[2]+Vector((q*.005,-.012,0)),p[3]]
   pathmesh('Riftwarden helm • honed fin edge '+str(q),pts,[.004,.0045,.003,.0008],[.003]*4,silver,kit,slot,'head',steps=45,n=12,normal=(q,0,0))
   # Little engraved luminous vein in the fin, not indiscriminate glow.
   pathmesh('Riftwarden helm • restrained glyph '+str(q),[base+Vector((q*.015,-.003,.02)),base.lerp(tip,.52)+Vector((q*.021,0,0)),tip+Vector((q*.003,-.003,-.022))],[.0015,.002,.0006],[.0012]*3,soul,kit,slot,'head',steps=35,n=8,normal=(q,0,0))
 # Raised stylized broken-sun emblem on the actual crown brow.
 A=helm(0,.24,kit);A.y-=.008
 for q in (-1,1):
  pts=[A+Vector((q*x,y,z)) for x,y,z in [(.002,0,-.020),(.015,.001,-.007),(.018,.002,.006),(.010,0,.019),(.005,0,.024)]]
  pathmesh(kit+' helm • oath sun crescent '+str(q),pts,[.002,.004,.0035,.002,.0007],[.0015]*5,soul if rift else trim,kit,slot,'head',steps=41,n=10)
 pathmesh(kit+' helm • oath spear crest',[A+Vector((0,0,-.019)),A+Vector((0,-.001,.010)),A+Vector((0,0,.029))],[.0018,.0035,.0006],[.0015]*3,soul if rift else trim,kit,slot,'head',steps=28,n=10)
shell_helmet('oathbound');shell_helmet('riftwarden')
scene['headwear_refinement']='Original shaped tailored hood with real seams and hems; anatomically cut, distinct forged helmets with open face, contoured cheek plates, hinges, raised edgework and engraved details.'
# Return to authored default pose, retain all prior action data.
rig.animation_data.action=bpy.data.actions['Idle • drawn weapon'];scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
