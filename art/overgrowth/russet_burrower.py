"""Restore the painted Root Crawler on the original six-part spine and jaws."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from math import pi,sin,cos
from mathutils import Vector
from forest_carving import carve,seal,stain,fitted,lens,lock,S
from sculpt_kit import material,gauss,clamp,mix,grade,path,loft,mesh,ellipsoid,MATTE
retained=('flexible articulated root segment','burrower wedge head','hooked rustwood claw',
 'inside of thorn jaw','segmented digging limb','digging foot point','forked tail')
original=carve('root_crawler','russet_burrower','carmine_cap',retained)
skin=material('Overgrowth • Russet burrower cuticle',.70,.023)
wood=material('Overgrowth • Russet ironwood',.76,.034)
for o in original:
 name=o.name
 def paint(p,a,t):
  x,y,z=p;u=abs(x)
  band=.84+.11*cos(a*5+t*7)+.067*sin(a*11-4*t)
  ink=mix('#071423','#39233a',S(.14,.32,z))
  if 'articulated' in name:
   ink=mix(ink,'#135059',.80*S(.24,.41,z))
   ink=mix(ink,'#1f8276',.66*gauss(t,.31,.096))
  if 'wedge head' in name:
   ink=mix(ink,'#923227',S(.223,.390,z))
   ink=mix(ink,'#110d22',.93*gauss(u,.136,.082)*gauss(z,.291,.085))
  if 'hooked rustwood' in name:
   ink=mix('#2c1928','#bd4824',S(.11,.48,t))
   ink=mix(ink,'#f5b456',S(.62,.88,t))
   ink=mix(ink,'#ffda91',S(.88,.98,t))
   band*=.81+.25*sin(a*8-t*8)
  if 'thorn jaw' in name:ink=mix('#9a4429','#ffeaa7',S(.03,.71,t))
  if 'limb' in name:
   ink=mix('#121329','#49243b',S(.11,.23,z))
   ink=mix(ink,'#e2682b',.82*gauss(t,.44,.117))
   ink=mix(ink,'#b53730',.79*gauss(t,.72,.045))
  if 'foot point' in name:ink=mix('#712431','#ffcf7f',S(.07,.79,t))
  if 'forked tail' in name:ink=mix('#5b1a2a','#ffb951',S(.2,.94,t))
  return grade(ink,band)
 stain(o,wood if any(q in name for q in ('rustwood','thorn jaw','forked tail')) else skin,paint)
# The original claws and soft body remain fully articulated. Fit the
# brow and mouth to a narrow wedge flaring into the first armor segment.
def face(x,y,z,a,t):
 f=max(0,-sin(a))
 y+=f*(.029*gauss(abs(x),.137,.06)*gauss(z,.286,.063)-.030*gauss(x,0,.049))
 return x,y,z+.006*sin(a*3+5*t)
def mask(p,a,t,g):
 x,y,z=p;u=abs(x)
 ink=mix('#19192b','#b24025',S(.168,.371,z))
 ink=mix(ink,'#0d1221',.97*gauss(u,.136,.101)*gauss(z,.293,.082))
 ink=mix(ink,'#ffc069',.81*(1-S(.009,.035,u))*S(.296,.414,z))
 return grade(ink,.88+.12*cos(a*11+t*3)-.1*g)
loft('Widow peak head',[(.132,0,-.666,.085,.074),(.197,0,-.667,.176,.120),
  (.271,0,-.658,.216,.126),(.337,0,-.630,.208,.122),(.392,0,-.603,.123,.079),
  (.421,0,-.575,.048,.019)],skin,'#682332','head',n=44,m=28,sculpt=face,paint=mask,relief=.052)
# Knots in the armor follow actual broken twigs. Offset the pith so
# the alternating spring and summer growth turns around a natural scar.
def grain(name,center,normal,w,h,bone):
 c=Vector(center);n=Vector(normal).normalized();u=Vector((0,0,1)).cross(n).normalized();v=n.cross(u).normalized()
 section=[(.015,.137,'#431927'),(.201,.179,'#bd5628'),(.348,.203,'#ffb450'),
   (.388,.116,'#8d2e28'),(.421,.227,'#ffad45'),(.631,.201,'#e8893c'),(.68,.141,'#82312c'),
   (.73,.225,'#ffdc75'),(.808,.208,'#f8ac4c'),(.867,.139,'#53192b'),(1.,.016,'#8e392a'),
   (.89,-.448,'#5a2330'),(.61,-1.28,'#33162e')]
 nn=12;verts=[];uv=[];faces=[];colors=[]
 for i,(r,z,tone) in enumerate(section):
  for j in range(nn):
   a=j*2*pi/nn
   wav=1+.042*sin(4*a+r*2)+.069*cos(3*a+.7*r)+.057*cos(a*2-r)
   x=r*cos(a)*wav-.14*(1-r);y=r*sin(a)*wav+.117*(1-r)
   serr=.066*sin(3*a+.34*r)*r+.1*r*r*cos(5*a)
   verts.append(c+u*(w*x)+v*(h*y)+n*w*(z+serr))
   uv.append((.5+.39*x,.5+.39*y))
   crack=(j==2 and r>.56) or (j==9 and r>.73)
   colors.append(grade(tone,.53 if crack else .88+.092*cos(j*1.11)))
   if i:
    m=(i-1)*nn+j;l=(i-1)*nn+(j+1)%nn
    faces.append((m,l,l+nn,m+nn))
 last=nn*(len(section)-1);faces.extend([tuple(reversed(range(nn))),tuple(last+j for j in range(nn))])
 fitted(mesh('Ironwood knot '+name,verts,faces,wood,bone,colors,uv))
grain('brow',(0,-.756,.37),(0,-1,.64),.058,.069,'head')
grain('shoulder',(-.114,-.316,.412),(-.22,-.42,1),.061,.059,'seg1')
grain('tail',(.024,.815,.359),(.29,.32,1),.038,.032,'seg5')
# Set the feeding palps behind the digging fangs and above the moving jaws.
ellipsoid('Recessed lip',(0,-.793,.186),(.103,.023,.057),MATTE(),'#2e1122','head',n=18,m=11)
for s in [-1,1]:
 lock('Lower palp '+str(s),[(s*.112,-.702,.171,.019,.009),(s*.092,-.768,.138,.039,.019),
   (s*.061,-.804,.121,.027,.019),(s*.015,-.835,.138,.002,.002)],
   (.25*s,-1,-.54),'#bd542c',wood,'head',shade='#291325',edge='#ffc376',turn=s*.26)
for s,k in [(-1,'L'),(1,'R')]:
 c,u,v,n=lens('Garnet',(.143*s,-.765,.286),(.61*s,-1,.62),.097,.089,.041,
  'head',s,'#950332','#ff8864','#491136',tilt=.212,brow=.147,squint=.226)
 path('Chisel lid '+k,[c+u*(s*x)+v*z+n*y for x,y,z in [
  (-.092,.001,-.006),(-.061,.005,.049),(.012,.005,.074),(.073,.005,.067),(.102,.002,.058)]],
   [.004,.011,.016,.014,.003],[.005,.011,.015,.013,.002],MATTE(),'#1d1427','head',steps=14,n=8,relief=.026)
 fitted(lock('Verdigris cheek '+k,[(s*.061,-.835,.244,.005,.005),(s*.129,-.797,.228,.025,.019),
   (s*.215,-.737,.246,.041,.027),(s*.240,-.633,.283,.002,.002)],
   (.42*s,-1,.29),'#fac462',wood,'head',shade='#6a1932',edge='#e1fa95',turn=s*.51))
 # Tall arched, scuffed brow curling over the antenna base.
 fitted(lock('Copper brow '+k,[(s*.042,-.784,.325,.008,.007),(s*.104,-.709,.356,.044,.031),
   (s*.170,-.657,.379,.063,.046),(s*.258,-.573,.391,.003,.002)],
   (.61*s,-1,.89),'#d48642',wood,'head',shade='#39183a',turn=.71*s))
 lock('Ear shield '+k,[(s*.159,-.696,.298,.024,.014),(s*.198,-.629,.325,.052,.032),
   (s*.216,-.554,.327,.062,.041),(s*.261,-.449,.386,.002,.003)],
   (s*.88,-.48,.82),'#c43f27',wood,'head',shade='#44152b',turn=s*1.13)
 # Sweep each barbel outwards to leave both irises clear as it approaches.
 path('Pilose barbel '+k,[(s*.056,-.716,.331),(s*.086,-.742,.407),
   (s*.162,-.754,.464),(s*.229,-.778,.454),(s*.276,-.808,.393)],
   [.028,.021,.017,.012,.006],[.022,.017,.015,.011,.006],
   wood,'#b95c2b','head',steps=24,n=10,normal=(0,-1,0),relief=.045,
   paint=lambda p,a,t,g:grade(mix('#632638','#e48c34',S(.34,.93,t)),.77+.14*cos(a)+.24*gauss(t,.69,.07)))
 ellipsoid('Sense pearl '+k,(s*.276,-.808,.393),(.019,.018,.021),wood,'#ffbd49','head',n=14,m=8)
 # A chitinous ridge on each mandible splits into an outer thorn.
 for j in range(2):
  X=.04*j
  lock('Iron fang '+k+str(j),[(s*(.135+X),-.674,.213,.015,.011),(s*(.177+X),-.777,.212,.039,.028),
    (s*(.201+X),-.879,.168,.034,.024),(s*(.152+X*1.7),-.981,.132+.02*j,.003,.002)],
    (.64*s,-.23,1),'#fbab4e' if j else '#ab3028',wood,'jaw'+k,shade='#522031',turn=j*.39)
 lock('Whisker thorn '+k,[(s*.161,-.716,.182,.012,.011),(s*.231,-.756,.199,.036,.025),
   (s*.279,-.738,.226,.033,.018),(s*.316,-.688,.233,.002,.002)],
   (.26*s,-.73,1),'#dc4c2d',wood,'jaw'+k,shade='#571928',turn=.85*s)
 for i in range(2):
  x=.024+.028*i
  path('Mouth hook '+k+str(i),[(s*x,-.817,.217),(s*(x+.006),-.839,.192),
    (s*(x-.003),-.849,.168-.016*i)], [.020,.014,.001],[.018,.013,.001],wood,'#f7da8f','head',steps=8,n=8,relief=.034)
# Overlapping ironwood tergites, sculpted around the moving root.
# Each shell has a raised central keel and two rolled lips.
# Keep one continuous closed skin on every segment including the underside.
centers=[-.48,-.23,.045,.30,.54,.76]
for j,y in enumerate(centers):
 k='body' if j==0 else 'seg'+str(j)
 r=[.185,.210,.215,.19,.155,.105][j];h=[.170,.205,.204,.184,.145,.105][j]
 z=.22 if j<5 else .23;length=[.18,.18,.178,.16,.148,.142][j]
 def plate(p,a,t,g):
  X,Y,Z=p;u=abs(X);crest=S(.74,1.12,(Z-z)/h)
  wave=.72+.15*cos(17*a+4*t+j)+.072*sin(31*a+t*8)
  ink=mix('#130e20','#4d1c38',S(.36,.89,(Z-z)/h))
  ink=mix(ink,'#992f24',.57*crest)
  ink=mix(ink,'#da6438',.63*gauss(X,0,r*.12)*crest)
  ink=mix(ink,'#681429',.82*gauss(t,.61,.11))
  ink=mix(ink,'#ff9d4a',.73*gauss(t,.76,.067))
  ink=mix(ink,'#321a32',.83*S(.81,.98,t))
  return grade(ink,wave)
 path('Cleft iron shield '+str(j),[(0,y-length,.221+h*.38),(.008*sin(j),y-.077,z+h*.72),
  (.007*cos(j),y+.031,z+h*.684),(0,y+length*.72,z+h*.46),(0,y+length,z+h*.20)],
  [r*.42,r*.871,r*1.023,r*.883,r*.28],[h*.17,h*.379,h*.40,h*.266,h*.068],
  wood,'#922332',k,steps=19,n=26,normal=(0,0,1),relief=.136,paint=plate)
 lock('Raised keel '+str(j),[(0,y-length*.68,z+h*.87,.011,.011),
  (.006*sin(j),y-.038,z+h*1.052,r*.305,h*.127),(.011*cos(j),y+.06,z+h*1.092,r*.22,h*.131),
  (.053*cos(j),y+length*.87,z+h*[1.22,1.16,1.26,1.18,1.46,1.51][j],.002,.002)],
  (0,-.25,1),'#d15b29',wood,k,shade='#3c1329',turn=.78*j)
 for s in [-1,1]:
  # Pigmented shelf fungi catch the light across the joint.
  tone='#39b096' if j%2 else '#147279'
  lock('Jade shelf '+str(j)+'.'+str(s),[(s*r*.20,y-.063,z+h*.83,.015,.014),
    (s*r*.53,y-.026,z+h*1.057,r*.22,h*.142),(s*r*.81,y+.065,z+h*.903,r*(.23+.038*cos(j+s)),h*.15),
    (s*r*(1.13+.18*sin(j+s)),y+.157+.039*cos(j+2*s),z+h*.78,.002,.003)],(.57*s,-.18,1),tone,wood,k,
    edge='#f2d982',shade='#0d2e3a',turn=s*.84+j)
  lock('Scute thorn '+str(j)+'.'+str(s),[(s*r*.32,y-.108,z+h*.76,.013,.012),
    (s*r*.8,y-.058,z+h*.71,r*.31,h*.14),(s*r*1.01,y+.042,z+h*.48,r*.33,h*.20),
    (s*r*1.47,y+.178,z+h*.50,.002,.002)],(.83*s,-.34,.97),'#941a2e',wood,k,
    edge='#ffb762',shade='#32172f',turn=s*.87+j)
# Each tough shank carries a short, pointed amber greave. Vary their
# length down the body. Preserve the original skinned toes and knee bends.
for j in range(5):
 y=centers[j];r=[.17,.18,.19,.17,.145][j];h=.22+.03*sin(j)
 for s,k in [(-1,'L'),(1,'R')]:
  name=k+str(j)
  lock('Knee blade '+name,[(s*(r-.022),y,.232,.013,.016),(s*(r+.081),y+.013,h+.043,.052,.035),
   (s*(r+.161),y+.051,h+.037,.049,.032),(s*(r+.213),y+.100+.011*j,h+.072,.002,.002)],
    (.43*s,-.58,1),'#a73e27',wood,'leg'+name,shade='#561928',turn=s*.49+j)
  lock('Ankle bristle '+name,[(s*(r+.11),y+.036,h,.012,.008),
   (s*(r+.175),y+.046,h+.01,.044,.031),(s*(r+.236),y-.012+.031*j,.162,.035,.022),
   (s*(r+.28),y-.057+.046*j,.129,.002,.003)],
   (.84*s,-.584,.83),'#5b1c2c',skin,'shin'+name,shade='#271333',turn=-s*.39+j)
# A patch of pale chanterelles, the same amber species as on the path.
# The fluted lip is continuous with the narrow foot of each stem.
for i,(x,y,z,r,h,k) in enumerate([
  (-.081,.279,.382,.049,.073,'seg3'),(-.137,.306,.363,.038,.056,'seg3'),
  (.133,.541,.329,.045,.078,'seg4'),(.085,.569,.352,.030,.049,'seg4'),
  (-.042,.752,.312,.035,.081,'seg5')]):
 s=-1 if x<0 else 1
 def gills(x,y,z,a,t):
  f=S(.41,.9,t)
  return x+.004*cos(a*3)*f,y+.005*sin(5*a)*f,z+.006*cos(4*a+.4*i)*f
 def paint(p,a,t,g):
  ink=mix('#a54728','#ffe792',S(.14,.58,t))
  ink=mix(ink,'#fd752a',S(.70,.88,t))
  ink=mix(ink,'#973124',S(.95,1,t))
  return grade(ink,.87+.105*cos(8*a+t))
 loft('Amber frill '+str(i),[(z-.019,x,y,r*.17,r*.17),
   (z+.19*h,x,y,r*.28,r*.27),(z+.53*h,x+s*.01,y+.006,r*.27,r*.21),
   (z+.71*h,x+s*.017,y+.007,r*.81,r*.77),(z+.83*h,x+s*.018,y+.006,r,r*.92),
   (z+h,x+s*.019,y+.004,r*.32,r*.29)],wood,'#e77525',k,n=18,m=12,relief=.061,sculpt=gills,paint=paint)
seal(3650,dict(eyes='Garnet lens',shells='Cleft iron shield',jade='Jade shelf',legs='Knee blade',fangs='Iron fang',fungi='Amber frill',barbels='Pilose barbel',knots='Ironwood knot',palps='Lower palp'))
