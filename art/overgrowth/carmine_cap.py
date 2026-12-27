"""Capling, a winter field mushroom. Build over the Bramble Hound master."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from math import pi,cos,sin
from mathutils import Vector
from forest_carving import carve,seal,stain,fitted,lens,lock,S
from sculpt_kit import material,gauss,clamp,mix,grade,path,loft,ellipsoid,MATTE,mixbone
retained=('twisted fleshy stem','arm stem fold','tiny finger','short weight-bearing foot','root toe',
 'asymmetric fluted russet cap','fitted cap wart scale','pale cap fleck','radial lamella')
original=carve('capling','carmine_cap','briar_wolf',retained)
down=material('Overgrowth • Carmine down and gill',.84,.01)
wax=material('Overgrowth • Carmine lacquered pileus',.61,.022)
for o in original:
 name=o.name
 # Follow the actual uneven edge. The rim carries a warm stripe against
 # a cool wine lip. A few radial brush groups converge at the crown.
 def paint(p,a,t):
  x,y,z=p
  if 'russet cap' in name:
   r=t*14
   wave=.49+.27*sin(4*a+r*.27)+.16*sin(a*11-.4*r)+.08*cos(17*a+r*.42)
   ink=mix('#760e35','#ed3f26',.17+.73*wave)
   ink=mix(ink,'#6a1435',.60*gauss(r,1.24,1.67))
   brush=gauss(r,4.51,1.79)*max(0,cos(a*14+.41*r+.4*sin(a*5)))**2
   ink=mix(ink,'#ff7843',(.18*wave+.24*brush)*gauss(r,4.15,1.85))
   ink=mix(ink,'#620e36',.86*S(4.71+.51*wave,6.04+.33*wave,r))
   ink=mix(ink,'#ffa447',(.33+.53*wave)*gauss(r,6.97,.32))
   ink=mix(ink,'#390f2f',.88*S(7,8,r))
   ink=mix(ink,'#fcae7e',.62*S(8.2,10,r))
   return grade(ink,.76+.19*wave+.13*cos(a*26+r*.22))
  if 'wart scale' in name:
   u=a/(2*pi)-.5;v=t-.5
   r=(u*u+v*v)**.5
   ink=mix('#fff4ba','#ffd692',S(.15,.44,r))
   return mix(ink,'#a83d27',.61*S(.39,.56,r))
  if 'fleck' in name:return '#ffda90'
  if 'lamella' in name:
   return mix('#631736','#ffd999',S(.689,.656,z)*(.72+.21*cos(a)))
  if 'root toe' in name or 'tiny finger' in name:
   return grade(mix('#c2614b','#ffe6a1',S(.09,.64,t)),.77+.13*cos(a*3))
  if 'foot' in name:return mix('#402139','#ad4141',S(.09,.87,t))
  if 'arm stem' in name:return mix('#671634','#fb9a4c',S(.22,.98,t))
  ink=mix('#4a162e','#fdb061',S(.045,.21,z))
  ink=mix(ink,'#ac2c42',S(.22,.30,z))
  ink=mix(ink,'#ffcc95',S(.41,.51,z))
  return grade(ink,.74+.18*cos(a*9+7*z)+.06*cos(a*17))
 stain(o,wax if any(q in name for q in ('russet cap','wart scale','fleck','root toe')) else down,paint)

# Fit thicker golden gills to the underside of the real, uneven cap.
# The dark slots between them retain the fine original lamellae.
cap=next(o for o in original if 'russet cap' in o.name)
cap.data.materials[1]=down
assert len(cap.data.vertices)==80*15
for i in range(0,80,4):
 def rib(ring,col,drop):
  v=cap.data.vertices[ring*80+col%80].co
  return (v.x,v.y,v.z-drop)
 path('Golden pleat '+str(i//4),[rib(12,i,0),rib(11,i,.003),rib(10,i+1,.015),
    rib(9,i+1,.014+.005*sin(i*.62)),rib(8,i+1,-.003)],
    [.004,.017,.030,.021,.003],[.004,.013,.020,.017,.005],down,
    '#ffd391','cap',normal=(0,0,1),steps=10,n=8,relief=.032,
    paint=lambda p,a,t,g:mix('#832441','#ffc072',gauss(t,.62,.48)*(.57-.35*sin(a))))

# Pear-shaped face with a broad forehead, dimpled cheeks, eyes set high
# over the upper stem and a turned-up snout to clear the overhanging lip.
def sculpt(x,y,z,a,t):
 f=max(0,-sin(a))
 y+=f*(.027*gauss(abs(x),.111,.067)*gauss(z,.488,.076)-.027*gauss(x,0,.063)*gauss(z,.428,.042)
    -.014*gauss(abs(x),.147,.036)*gauss(z,.395,.032))
 return x,y,z+.009*cos(a*3.2)*sin(t*3.1)
def mask(p,a,t,g):
 x,y,z=p;u=abs(x);f=max(0,-sin(a))
 ink=mix('#8b313f','#fff0b4',S(.303,.437,z))
 ink=mix(ink,'#c6764d',S(.495,.612,z))
 ink=mix(ink,'#45122d',.91*gauss(u,.114,.105)*gauss(z,.481,.111)*S(.1,.61,f))
 ink=mix(ink,'#ffae66',.58*gauss(z,.394,.069)*gauss(u,.136,.112))
 ink=mix(ink,'#ffe9af',S(.52,.77,f)*(1-S(.035,.073,u)))
 return grade(ink,.94+.05*sin(a*11+t*4)-.13*g)
loft('Chanterelle cheeks',[(.294,0,-.136,.072,.064),(.338,.002,-.144,.169,.137),
 (.393,.004,-.142,.247,.180),(.457,.006,-.158,.247,.197),(.535,.008,-.147,.233,.181),
 (.61,.015,-.085,.205,.158),(.657,.028,-.015,.137,.121)],down,'#ffdca9','head',
 n=52,m=36,relief=.045,sculpt=sculpt,paint=mask)
for s,k in [(-1,'L'),(1,'R')]:
 c,u,v,n=lens('Blackberry',(s*.113+.003,-.298,.492),(.435*s,-1,.412),.094,.105,.038,'head',s,
   '#7424bc','#ffa3d8','#38155b',tilt=.044,brow=.065,squint=-.04)
 # Thin eyelid merges with the socket, tapering to a flared outer tip.
 path('Velvet lid '+k,[c+u*(s*x)+v*z+n*y for x,y,z in [
  (-.090,.001,.023),(-.054,.003,.077),(.003,.004,.098),(.066,.004,.072),(.089,.004,.039),(.114,.002,.062)]],
  [.002,.009,.014,.015,.012,.002],[.002,.009,.013,.014,.012,.001],MATTE(),'#2d1329','head',steps=17,n=8,relief=.023)
 # Swooping cream ruff with three tiny cheek markings.
 for i,(x,z,r,dx,dy,dz) in enumerate([(.13,.406,.053,.159,.123,.047),(.127,.371,.049,.145,.128,-.022),
   (.107,.349,.043,.123,.096,-.043)]):
  fitted(lock('Cheek down '+k+str(i),[(s*x,-.299,z,.013,.012),(s*(x+.049),-.277,z+.001,r*.78,.027),
    (s*(x+.083),-.218,z+.40*dz+.012,r,.034),(s*(x+dx),-.281+dy,z+dz,.002,.002)],
    (.66*s,-1,.048),'#ffdc94',down,'head',shade='#b14837',edge='#fff3cb',turn=i*.5*s))
 for i,(x,y,z) in enumerate([(.139,-.301,.365),(.166,-.293,.372),(.154,-.297,.351)]):
  ellipsoid('Spore freckle '+k+str(i),(s*x,y,z),(.009,.006,.006),down,'#b24935','head',n=9,m=6)
 # A folded sleeve wraps around each animated wrist. Keep the fingers free.
 def sleeve(x,y,z,a,t):
  # Six shallow undulations running into a rolled, scalloped hem.
  scallop=.48+.52*cos(6*a+t*.95)
  x+=.008*cos(a)*scallop
  y+=.008*sin(a)*scallop
  z-=.018*scallop*(1-S(.08,.36,t))
  return x,y,z
 def sleeve_ink(v,a,t,g):
  ridge=.5+.5*cos(6*a+t*.95)
  ink=mix('#a62135','#df4e25',.11+.89*ridge)
  ink=mix(ink,'#ffaf48',.79*gauss(t,.157,.084))
  ink=mix(ink,'#4c1f2e',.68*gauss(t,0,.115))
  return grade(ink,.71+.21*ridge+.09*S(.29,.57,t))
 fitted(loft('Fluted cuff '+k,[(.224,.224*s,-.142,.056,.048),(.246,.239*s,-.127,.085,.066),
   (.303,.231*s,-.076,.091,.094),(.342,.207*s,-.038,.073,.077),(.379,.164*s,.004,.058,.061)],
   down,'#ce3423',lambda p,t:mixbone('arm'+k,'hand'+k,(.45-t)*.96),
   n=26,m=14,sculpt=sleeve,paint=sleeve_ink,relief=.026))
# Snub nose, crescent mouth, one protruding baby tooth.
ellipsoid('Truffle nose',(.003,-.369,.417),(.026,.019,.019),MATTE(),'#512037','head',n=17,m=10)
ellipsoid('Pleased smile',(.005,-.338,.368),(.060,.015,.037),MATTE(),'#2f1326','head',n=24,m=14)
ellipsoid('Warm tongue',(.009,-.352,.349),(.034,.006,.015),down,'#fa7065','head',n=16,m=9)
loft('Milk tooth',[(.369,-.020,-.354,.004,.003),(.387,-.020,-.354,.013,.009),
 (.399,-.021,-.347,.013,.008)],down,'#fff7e0','head',n=12,m=6)
for s in [-1,1]:
 path('Smile fold '+str(s),[(.003,-.365,.416),(.003+.032*s,-.353,.395),(.003+.065*s,-.335,.398),
    (.003+.080*s,-.316,.412)],[.007,.014,.009,.002],[.006,.015,.008,.003],down,
    '#ffe7aa','head',steps=12,n=8,normal=(0,-1,.04))
# The half-open outer veil encircles the torso. The back scallops retain
# the frilled mantle, with leaf-shaped collar folds over the shoulders.
for j in range(15):
 a=j*2*pi/15+.126;X=cos(a);Y=sin(a);z=.162+.019*cos(a*4)+.012*sin(3*a)
 def at(r,h,w,d,q=0):return (X*r-Y*q,.022+Y*r*.87+X*q,h,w,d)
 lock('Veil fold '+str(j),[at(.153,.352,.021,.014),at(.218,.302,.075,.033,.018),
  at(.232,.241,.066,.036,.026),at(.223,z,.003,.004,-.002)],(X,Y,.11),
  '#bc2631' if Y>-.52 else '#f9ce87',down,'body',shade='#53122e',edge='#ffae52',turn=a)
 if Y>-.26:
  lock('Snow ruff '+str(j),[at(.15,.458,.016,.009),at(.197,.410,.068,.036,.008),
   at(.224,.357,.063,.039,.016),at(.268,.300+.022*cos(a*3),.002,.002,.004)],(X,Y,.17),
   '#ffd38a',down,'body',shade='#a03138',edge='#fff6c6',turn=a+.78)
# One asymmetrical young wood sorrel rosette growing out of the cap.
# Its unfurling leaf, red stem and gold spores ride the swaying cap bone.
seed=Vector((-.409,-.151,.826))
for j,(target,w,z) in enumerate([((-.524,-.112,.922),.054,.031),((-.396,-.038,.975),.061,.008),
   ((-.327,-.197,.934),.041,.015),((-.489,-.237,.793),.034,.031)]):
 b=Vector(target);p=seed.lerp(b,.32)+Vector((0,-.026,z));q=seed.lerp(b,.76)+Vector((0,-.036,z*.7))
 fitted(lock('Sorrel leaf '+str(j),[(*seed,.007,.009),(*p,.72*w,.016),(*q,w,.019),(*b,.002,.003)],
   (-.45,-1,.61),'#67c589' if j%2 else '#22a787',wax,'cap',shade='#0a3035',edge='#e3e677',turn=j*.7))
for j,(x,y,z,r) in enumerate([(-.423,-.197,.865,.023),(-.447,-.212,.836,.016),(-.392,-.221,.842,.013)]):
 ellipsoid('Gold spore '+str(j),(x,y,z),(r,r*.91,r),wax,'#ffbb3d','cap',n=13,m=8)
seal(4100,dict(eyes='Blackberry lens',sorrel='Sorrel leaf',gills='Golden pleat',down='Cheek down',veil='Veil fold',sleeve='Fluted cuff'))
