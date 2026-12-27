"""Sculpt the Bramble Hound on the preserved Moss Beetle forest master."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from math import sin,cos
from mathutils import Vector
from forest_carving import carve,seal,stain,fitted,lens,lock,S
from sculpt_kit import material,gauss,clamp,mix,grade,path,loft,ellipsoid,GLINT,GLOSS,MATTE
retained=('continuous lupine ribcage','sculpted shoulder blade','sculpted haunch fibers','haunch carved fiber',
 'continuous neck','sculpted wolf skull','separate lower muzzle','dark canine nose','nose nostril','muzzle snarl crease',
 'ivory upper fang','tall carved ear','articulated hock','root toe and nail','thorned branch tail','tail thorn vane')
original=carve('bramble_hound','briar_wolf','velvet_stag',retained)
pelt=material('Overgrowth • Midnight guard hair',.84,.01)
briar=material('Overgrowth • Thorn and autumn copper',.60,.043)
for o in original:
 name=o.name
 if any(q in name for q in ['nose nostril','muzzle snarl','ivory upper fang']):continue
 def colour(v,a,t):
  x,y,z=v;u=abs(x)
  # A cold flank darkens towards the belly. Keep the copper crest, pale
  # muzzle and stockings, and protect the dark edges of the carpal folds.
  hair=.79+.15*cos(7*a+t*8)+.066*sin(17*a-4*t)
  ink=mix('#131321','#353045',S(.22,.84,z))
  if 'wolf skull' in name:
   ice=S(.633,.842,z)
   ink=mix('#e5b982','#392737',ice)
   ink=mix(ink,'#bf3e29',S(.710,.928,z)*.83)
   ink=mix(ink,'#ffdda3',(1-S(.024,.049,u))*S(.670,.802,z))
   ink=mix(ink,'#120e1c',.86*gauss(u,.112,.077)*gauss(z,.795,.068))
  elif 'lower muzzle' in name:ink=mix('#ffe1a6','#8c4935',S(.584,.652,z))
  elif 'canine nose' in name:ink=mix('#080812','#243047',S(.635,.728,z))
  elif 'root toe' in name:
   ink=mix('#c4834c','#fde1a6',S(.04,.83,t))
  elif 'hock' in name:
   ink=mix('#131427','#554057',S(.13,.57,z))
   ink=mix(ink,'#cf5732',.60*gauss(z,.285,.064))
   ink=mix(ink,'#eda364',.84*(1-S(.064,.167,z)))
  elif 'ear' in name:ink=mix('#18111e','#943a30',S(.89,1.11,z))
  elif 'haunch carved' in name:ink=mix('#2c202d','#a85431',S(.37,.74,z))
  elif 'thorn' in name:ink=mix('#47212b','#ff8b41',S(.20,.94,t))
  return grade(ink,hair)
 stain(o,briar if any(q in name for q in ('canine nose','thorn','toe')) else pelt,colour)
# Broader forehead merging into the existing muzzle with deep eye sockets.
# The skull is narrower behind the ears, and the bridge tilts towards the nose.
def surface(x,y,z,a,t):
 f=max(0,-sin(a))**1.6
 pocket=gauss(abs(x),.114,.071)*gauss(z,.789,.058)
 y+=f*(.037*pocket-.018*gauss(x,0,.039)*gauss(z,.831,.092))
 return x,y,z+.007*sin(a*3.1+t*4)
def mask(p,a,t,g):
 x,y,z=p;u=abs(x)
 ink=mix('#312034','#ad4735',S(.685,.875,z))
 flare=gauss(u,.095,.057)*gauss(z,.898,.048)
 ink=mix(ink,'#ed6d2d',.54*flare)
 ink=mix(ink,'#120f20',.91*gauss(u,.118,.076)*gauss(z,.79,.069))
 face=max(0,-sin(a))
 blaze=(1-S(.026,.045,u+.015*gauss(z,.824,.034)))*(1-S(.857,.928,z))
 ink=mix(ink,'#ffd99b',S(.41,.89,face)*blaze)
 return grade(ink,.87-.19*g+.095*sin(a*17+t*8))
loft('Lupine forehead',[(.646,0,-.594,.132,.101),(.721,0,-.635,.205,.142),(.786,0,-.633,.203,.152),
 (.856,0,-.616,.196,.140),(.921,0,-.577,.132,.118),(.942,0,-.552,.044,.056)],pelt,'#913733','head',n=48,m=32,relief=.064,sculpt=surface,paint=mask)
for s,k in [(-1,'L'),(1,'R')]:
 c,u,v,n=lens('Glacier',(.126*s,-.764,.797),(.59*s,-1,.58),.083,.071,.037,'head',s,
  '#007f93','#77f9ed','#082554',tilt=.24,brow=.19,squint=.21,rings=32)
 # Rolled eyelid, flame marking and a light guard tuft over each temple.
 path('Glacier lid '+k,[(s*.047,-.805,.788),(s*.095,-.781,.835),(s*.155,-.736,.854),
  (s*.195,-.699,.851),(s*.219,-.664,.873)],
  [.003,.012,.017,.013,.002],[.004,.013,.015,.011,.001],MATTE(),'#221223','head',steps=13,n=8,relief=.015)
 fitted(lock('Foxfire brow '+k,[(s*.035,-.778,.822,.004,.004),(s*.083,-.757,.863,.026,.024),
  (s*.142,-.699,.877,.039,.026),(s*.201,-.626,.936,.005,.003)],(.24*s,-1,.52),'#ff9e45',pelt,'head',turn=s*.39))
 fitted(lock('Cream tear '+k,[(s*.067,-.819,.767,.006,.006),(s*.118,-.784,.748,.026,.018),
   (s*.181,-.740,.758,.030,.019),(s*.228,-.659,.796,.003,.003)],(.30*s,-1,.21),'#ffe2ac',pelt,'head',turn=s*.3,shade='#71383b'))
 # A raised ear rim encloses the dark scooped concha and the cream tufts.
 lock('Ear flare '+k,[(s*.101,-.545,.813,.024,.018),(s*.154,-.557,.907,.089,.044),
    (s*.184,-.538,1.026,.053,.032),(s*.220,-.498,1.109,.003,.004)],(.24*s,-1,.26),
   '#cb502c',pelt,'head',turn=-s*.53,steps=15)
 lock('Dark concha '+k,[(s*.128,-.607,.864,.010,.009),(s*.155,-.605,.928,.046,.019),
    (s*.189,-.573,1.019,.027,.012),(s*.207,-.522,1.079,.002,.002)],(.34*s,-1,0),
   '#65283d',pelt,'head',turn=s*.18,edge='#a55442')
 for j in range(2):
  x=s*(.149+j*.035)
  lock('Ear down '+k+str(j),[(x,-.596,.867,.005,.004),(x,-.619,.904,.022,.013),
   (x+s*.007,-.61,.945,.018,.013),(x+s*.014,-.603,.99-j*.036,.002,.002)],(.22*s,-1,.18),
   '#f4b473',pelt,'head',shade='#903632',turn=.7*j)
 # Cut three planes from each side of the cheek. The upper plume flares
 # behind the temple, the lower two narrow into the raised throat.
 for j,(px,z,w,dx,dy,dz,color) in enumerate([
   (.151,.807,.048,.143,.209,.057,'#953126'),(.143,.765,.065,.155,.196,-.023,'#ea6b38'),
   (.121,.734,.076,.147,.194,-.087,'#f7d49b'),(.101,.687,.064,.112,.203,-.115,'#f3bb76')]):
  lock('Cheek ruff '+k+str(j),[(s*px,-.718,z,.008,.009),(s*(px+.058),-.677,z+.013,w*.72,.031),
    (s*(px+.108),-.602,z+dz*.53+.014,w,.047),(s*(px+dx),-.718+dy,z+dz,.003,.003)],
    (.63*s,-1,.39),color,pelt,'head',shade='#502332',turn=s*.8+j*.56)
 # Sculpt the whisker bed around the original snout and fang roots.
 fitted(lock('Broad whisker pad '+k,[(s*.042,-1.003,.637,.005,.005),(s*.071,-.935,.664,.034,.023),
  (s*.096,-.833,.685,.052,.026),(s*.112,-.756,.713,.028,.019)],(.84*s,-.61,.12),
  '#ffdfa8',pelt,'head',shade='#683e34',turn=.52*s))
 for j in range(3):
  ellipsoid('Whisker pore '+k+str(j),(s*(.090+.008*j),-.928+.023*j,.664+.014*(j%2)),(.006,.007,.006),
    MATTE(),'#352331','head',n=8,m=5)
lock('Crown forelock',[(0,-.694,.858,.022,.013),(-.011,-.634,.914,.056,.037),
 (.009,-.552,.946,.041,.023),(.038,-.484,.976,.003,.003)],(0,-.39,1),'#d55129',pelt,'head',shade='#89202d',turn=.41)
# Layer the nap around the moving scruff, sweeping down from the ears
# rather than breaking the neck contour with evenly spaced spikes.
for s,k in [(-1,'L'),(1,'R')]:
 for j,(x,y,z,x2,y2,z2,w,tone) in enumerate([
  (.034,-.614,.854,.148,-.331,1.021,.069,'#e95a2a'),
  (.088,-.592,.837,.239,-.358,.979,.075,'#ba3522'),
  (.145,-.568,.808,.282,-.315,.881,.087,'#a33924'),
  (.159,-.537,.738,.303,-.339,.712,.099,'#c74d2d'),
  (.155,-.541,.675,.280,-.370,.606,.095,'#e79955'),
  (.147,-.551,.617,.244,-.386,.474,.096,'#ffc983'),
  (.097,-.560,.602,.161,-.452,.388,.080,'#ffdfa4'),
  (.033,-.555,.559,.066,-.473,.331,.083,'#f9cd8f')]):
  a=Vector((s*x,y,z));b=Vector((s*x2,y2+.032+.025*sin(j),z2+.018*cos(j*2.67)))
  p=a.lerp(b,.33)+Vector((s*.026,-.063,.04));q=a.lerp(b,.74)+Vector((s*.023,-.061,.018))
  n=(s*(.22+.48*sin(j*.45)),-.79,.87-j*.152)
  lock('Forked mane '+k+str(j),[(*a,.016,.013),(*p,w*.86,.048),(*q,w*.57,.029),(*b,.002,.003)],n,tone,pelt,'neck',
    shade='#541e2a' if j<4 else '#7e3e2b',turn=s*.72+.4*j)
 # Stroke the flanks with the ribcage. The flank markings stop above the
 # waist at the lumbar arch, preserving the tuck between fore and hind legs.
 for j,(x,y,z,y2,z2,w,tone) in enumerate([
  (.184,-.356,.684,-.075,.573,.075,'#74313a'),(.186,-.256,.655,.06,.512,.081,'#944235'),
  (.164,-.139,.663,.123,.546,.065,'#692234'),(.137,-.012,.656,.259,.531,.062,'#7f3731'),
  (.163,.279,.586,.561,.567,.074,'#852c2b'),(.207,.327,.556,.648,.451,.077,'#a6442b'),
  (.195,.34,.503,.626,.346,.071,'#cc6832')]):
  w0=.286 if j in (0,1,5) else .263 if j in (2,4,6) else .213
  lock('Winter guard hair '+k+str(j),[(s*x,y,z,.012,.018),(s*w0,(2*y+y2)/3,z-.017,w*.80,.028),
   (s*(w0-.011),(y+2*y2)/3,z2+.029,w*.56,.027),(s*(w0-.025),y2,z2,.002,.002)],
   (s,-.14,.35),tone,pelt,'body',shade='#191327',turn=.44*j,edge='#e08645')
 # Each wrist bends with the corresponding shin. Flat, spreading paw
 # pads surround the original foot tendons, ending in three hooked nails.
 for side in ('F','B'):
  a=side+k;front=side=='F';cy=-.385 if front else .570;dy=-.50 if front else .470
  x0=.20 if front else .18
  lock('Pastern shield '+a,[(s*.196,-.281 if front else .361,.326,.009,.013),
   (s*.210,(-.314 if front else .427),.266,.053,.038),
   (s*.195,(-.360 if front else .515),.136,.046,.037),
   (s*x0,cy,.078,.009,.009)],(.3*s,-1,.27),'#773338',pelt,'shin'+a,turn=.51*s)
  for j in range(2):
   lock('Windblown wrist '+a+str(j),[(s*(x0+.012),cy+.006,.19-.043*j,.006,.006),
    (s*(x0+.038),cy+.016,.154-.039*j,.038,.030),
    (s*(x0+.052),cy+.061,.132-.042*j,.028,.026),
    (s*(x0+.038),cy+.099+.021*j,.105-.045*j,.002,.003)],(.78*s,-1,.12),
    '#d4582e' if j==0 else '#fac57d',pelt,'shin'+a,turn=j+.58*s)
  path('Ball of paw '+a,[(s*x0,cy+.022,.083),(s*(x0+.007),cy,.066),
    (s*(x0+.015),dy,.04),(s*(x0+.015),dy-.031,.024)],[.038,.060,.068,.031],[.046,.058,.035,.018],
    pelt,'#d19152','paw'+a,steps=12,n=9,normal=(0,0,1),relief=.06)
  for j in range(3):
   kn=s*((.215 if front else .205)+.045*(j-1));tip=dy-.072+.009*abs(1-j)
   lock('Downy toe '+a+str(j),[(s*x0,cy,.075,.008,.011),
    (kn,dy+.042,.058,.034,.034),(kn,dy-.009,.041,.034,.026),(kn,tip+.008,.028,.009,.010)],
    (0,-.31,1),'#ffe5a2',pelt,'paw'+a,shade='#963d2a',turn=.35*j,steps=8)
   path('Hock claw '+a+str(j),[(kn,dy-.023,.04),(kn,tip+.004,.038),(kn,tip-.015,.012)],
    [.014,.012,.002],[.013,.011,.001],briar,'#704033','paw'+a,steps=8,n=7,normal=(0,0,1))
# A pair of rooted thorn canes meander between the guard hairs. Stagger
# the long hooked branches down the back and leave the tail mobile.
for s,k in [(-1,'L'),(1,'R')]:
 path('Rooted bramble '+k,[(s*.114,-.418,.74),(s*.148,-.21,.788),(s*.121,-.069,.730),(s*.091,.138,.643),
   (s*.129,.312,.629),(s*.088,.481,.704),(s*.053,.619,.584)],[.041,.047,.036,.048,.038,.043,.02],
   [.033,.046,.036,.041,.035,.038,.016],briar,'#6e342b','body',steps=26,n=10,normal=(0,0,1),relief=.18)
 for j,(y,h,x,l,rise) in enumerate([(-.334,.766,.124,.189,.215),(-.157,.739,.117,.181,.193),(-.017,.708,.111,.170,.134),
   (.157,.624,.089,.136,.104),(.272,.637,.127,.168,.135),(.425,.658,.103,.177,.153)]):
  y+=s*.024;rise+=s*.011*sin(j*2.1)
  def sap(v,a,t,g):
   ink=mix('#381b2a','#af4526',S(.08,.81,t))
   ink=mix(ink,'#f7ba6e',S(.64,.99,t))
   return grade(ink,.75+.19*cos(5*a+t*.7)-.18*g)
  path('Briar mantle '+k+str(j),[(s*x,y,h-.024),(s*(x+.040),y+.026,h+rise*.38),
    (s*(x+.077),y+.064,h+rise*.82),(s*(x+.078),y+l*.7,h+rise),(s*(x+.064),y+l,h+rise*.909)],
    [.051,.052,.038,.022,.002],[.046,.045,.043,.022,.002],briar,'#c6602e','body',steps=15,n=10,normal=(s,-.21,.58),relief=.11,paint=sap)
  for m in range(2 if j in (0,2,4) else 1):
   tx=x+.116+.043*m
   lock('Briar leaf '+k+str(j)+str(m),[(s*x,y,h,.006,.008),
    (s*(x+.057),y+.052,h+.040,.047,.023),
    (s*(x+.107),y+.102,h+.022-.039*m,.054,.021),
    (s*tx,y+.163-.019*m,h-.022-.057*m,.003,.003)],
    (.67*s,-.37,1),'#218174' if (m+j)%2==1 else '#679c48',briar,'body',shade='#092537',edge='#bbdc6e',turn=.42*j)
# The brush grows around the animated tail, retaining its original five
# small thorn vanes. White tips signpost the snap even from the rear.
for j,(x,y,z,w,tone) in enumerate([(-.080,.878,.708,.092,'#cb4527'),(.173,.994,.753,.090,'#97312d'),
  (.038,1.036,.673,.065,'#d86937'),(-.072,.982,.815,.074,'#ed7540'),(.196,1.067,.92,.052,'#ffe2a2'),
  (.097,1.069,.979,.056,'#ffd58b')]):
 a=Vector((.046,.797,.661)) if j>=3 else Vector((0,.606,.535))
 b=Vector((x,y,z))
 lock('Tail brush '+str(j),[(*a,.021,.015),(*(a.lerp(b,.42)+Vector((-.031,.008,.014))),w,.051),
  (*(a.lerp(b,.77)+Vector((-.013,.038,.003))),w*.82,.043),(*b,.003,.003)],(.66,-.57,.83),
  tone,pelt,'tail2' if j>=3 else 'tail1',shade='#592335',turn=.37*j)
# Long swept guard hair bridges the spine without burying the exposed
# thorn tips. Offset the underfur diagonally to break up the central seam.
for j,(y,z,l,h,w,tone) in enumerate([(-.488,.886,.239,.107,.086,'#b63219'),(-.369,.823,.231,.113,.10,'#bf3924'),
 (-.216,.779,.200,.106,.093,'#842032'),(-.084,.716,.179,.085,.079,'#6b1e31'),
 (.055,.677,.183,.056,.071,'#953125'),(.224,.633,.205,.115,.071,'#a22922'),
 (.397,.672,.199,.089,.079,'#7f2222'),(.505,.641,.207,.052,.076,'#742937')]):
 s=1 if j%2==0 else -1
 lock('Cinder crest '+str(j),[(s*.022,y,z-.063,.009,.012),(-s*.019,y+.034,z+.025,w,.052),
  (s*.015,y+l*.52,z+h*.77,w*.816,.048),(s*.017,y+l*.83,z+h,w*.455,.023),
  (s*.04,y+l,z+h*.86,.003,.003)],(.22*s,-.52,1),tone,pelt,'neck' if j<2 else 'body',turn=.44*j,
  shade='#261326',edge='#f35d26',steps=14)
for s,k in [(-1,'L'),(1,'R')]:
 for j,(x,y,z,dy,dz,w,ink) in enumerate([(.210,-.421,.735,.131,-.016,.045,'#bf572c'),
  (.218,-.371,.707,.173,-.134,.064,'#ce6639'),(.226,-.366,.623,.171,-.129,.060,'#fba651'),
  (.211,-.352,.570,.111,-.121,.051,'#ab3426'),(.214,-.311,.487,.118,-.134,.048,'#733039'),
  (.228,-.293,.443,.119,-.116,.033,'#de753c')]):
  lock('Shoulder cascade '+k+str(j),[(s*x,y,z,.018,.015),(s*(x+.045),y+.052,z+.012,w,.036),
   (s*.291,y+dy*.66,z+dz*.52,.046,.028),(s*.278,y+dy,z+dz,.002,.002)],(.92*s,-.49,.29),
    ink,pelt,'body' if j<4 else 'legF'+k,turn=.72*j,edge='#fca447')
 for j in range(3):
  t=.045*j
  lock('Tail guard '+k+str(j),[(s*.036,.633+t,.578,.024,.023),
   (s*(.094+.009*j),.738+t,.582+.075*j,.081-.01*j,.043),
   (s*.069+.034,.898+t,.582+.076*j,.054,.036),
   (s*.051+.077,.993+.028*j,.582+.097*j,.002,.003)],(.71*s,.088,.82),
   ['#a84234','#dc5e2f','#ffd293'][j],pelt,'tail1' if j<1 else 'tail2',turn=.33*j)
seal(4100,dict(eyes='Glacier lens',cheekRuff='Cheek ruff',briar='Briar mantle',claws='Hock claw'))
