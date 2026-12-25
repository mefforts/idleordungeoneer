"""Sculpted footwear on the existing anatomically articulated foot/shin rig.
Real sole, molded leather contour, overlapping forged sabatons and heel,
ankle folds, greave ridges, welt seam, buckle and individual lacing."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from core import *
rest()
erase(lambda o:o.get('asset_set') in ('wayfarer','oathbound','riftwarden') and str(o.get('equip_slot')).startswith('boots.'))
leather=bpy.data.materials['Darkleather'];leather2=bpy.data.materials['Leather'];brass=bpy.data.materials['Brass'];silver=bpy.data.materials['Silver'];iron=bpy.data.materials['Iron'];black=bpy.data.materials['Blackiron'];soul=bpy.data.materials['soul']
sole=mat('Boot • charcoal layered sole leather',(.029,.024,.022),.93)
welt=mat('Boot • warm worn welt leather',(.091,.048,.026),.88)
stitch=mat('Boot • faded tan waxed cloth stitch',(.26,.15,.087),.82)
# Anatomical transverse rows across actual foot axis. A slightly asymmetric
# toe box follows the foot rather than a capsule or ellipsoid.
YS=[-.177,-.169,-.149,-.121,-.090,-.058,-.024,.015,.046,.065,.073]
WS=[.004,.024,.040,.048,.050,.047,.042,.044,.040,.025,.004]
TOP=[.029,.048,.062,.074,.086,.106,.121,.132,.111,.083,.048]
CX=[-.008,-.007,-.006,-.003,0,.001,0,0,0,0,0]
def shape(y,q,u):
 w=interp_nonuniform(YS,WS,y);top=interp_nonuniform(YS,TOP,y);cx=q*(.10+interp_nonuniform(YS,CX,y))
 base=.019+.003*gauss(y,.053,.035)
 arch=(max(0,1-u*u))**.54
 return Vector((cx+w*u,y,base+(top-base)*arch))
def footweight(s):return 'foot.'+s
def ankweight(p,s):
 w=smooth((p.z-.086)/.085);return {'foot.'+s:1-w,'shin.'+s:w}
def meshboot(name,vs,fs,mt,k,s,wt,uv=None,mats=None,extra=()):
 ob=mesh(name,vs,fs,mt,k,'boots.'+s,wt,uv,closed=True)
 for m in extra:ob.data.materials.append(m)
 if mats:
  for p,j in zip(ob.data.polygons,mats):p.material_index=j
 return ob
def buildfoot(kit,s,q):
 M=68;N=48;v=[];f=[];uv=[]
 for i in range(M+1):
  y=mix(YS[0],YS[-1],i/M);top=interp_nonuniform(YS,TOP,y);w=interp_nonuniform(YS,WS,y);cx=q*(.10+interp_nonuniform(YS,CX,y))
  for j in range(N):
   a=2*pi*j/N;u=cos(a);z=shape(y,q,u).z if sin(a)>0 else .018+.002*abs(u)
   p=Vector((cx+w*u,y,z))
   # Long narrow flex ridges over the vamp at natural toe joints.
   if sin(a)>0:
    for c,bias,amp in [(-.083,.12,.0025),(-.052,.14,-.0023),(-.025,.17,.0031)]:
     p.z+=amp*gauss(y,c+bias*.03*u,.010)*(1-u*u)*sin(a)
   v.append(tuple(p));uv.append((j/N,i/M))
 for i in range(M):
  for j in range(N):
   a=i*N+j;b=i*N+(j+1)%N;f.append((a,b,b+N,a+N))
 f.extend([tuple(reversed(range(N))),tuple(M*N+j for j in range(N))]);meshboot(kit+' • continuous lasted leather vamp '+s,v,f,leather,kit,s,footweight(s),uv)
 # Real layered sole, welt, heel and tread. Use same anatomical outline
 # across several z-rows, not a floating plate beneath the foot.
 outline=[]
 for u in [-1,1]:
  ys=np.linspace(YS[0],YS[-1],60) if u>0 else np.linspace(YS[-1],YS[0],60)
  for y in ys:
   p=shape(float(y),q,u);p.x+=u*.004;p.y+=(-.002 if y<-.16 else .002 if y>.06 else 0);outline.append(p)
 N=len(outline);v=[];f=[];uv=[]
 for z,w in [(.005,.96),(.009,1),(.017,1),(.022,.98),(.026,.94)]:
  for j,p in enumerate(outline):
   # Footprint remains physical, with a slight heel lift on the underside.
   v.append((.10*q+(p.x-.10*q)*w,p.y,z+.003*gauss(p.y,.055,.038)));uv.append((j/N,z/.026))
 for i in range(4):
  for j in range(N):a=i*N+j;b=i*N+(j+1)%N;f.append((a,b,b+N,a+N))
 f.extend([tuple(reversed(range(N))),tuple(4*N+j for j in range(N))]);meshboot(kit+' • five-layer leather sole '+s,v,f,sole,kit,s,footweight(s),uv)
 points=[Vector((p.x,p.y,.022+.003*gauss(p.y,.055,.038))) for p in outline+[outline[0]]]
 pathmesh(kit+' • raised leather welt '+s,points,[.0032]*len(points),[.0022]*len(points),welt,kit,'boots.'+s,footweight(s),steps=140,n=10,normal=(0,0,1))
 for i in range(0,len(outline),3):
  p=outline[i];p.z=.024;d=(p-Vector((.10*q,.0,.024)));d.z=0;d.normalize();p1=p-d*.0015;p2=p+d*.0015
  pathmesh(kit+' • stitched sole welt '+s+'.'+str(i),[p1,p2],[.0009,.0009],[.0007,.0007],stitch,kit,'boots.'+s,footweight(s),steps=4,n=5,normal=(0,0,1))
 # Molded calf cross sections with compression folds where the ankle bends,
 # calf bulge and rolled boot cuff fitted to the existing shin.
 zs=[.086,.112,.135,.164,.200,.245,.300,.352,.397,.426]
 wx=[.041,.045,.045,.047,.048,.052,.057,.061,.058,.053]
 wy=[.044,.049,.048,.046,.047,.050,.056,.061,.059,.053]
 def calf(a,z):
  x=q*(.10+.006*smooth((z-.15)/.25));y=.015-.006*smooth((z-.15)/.25)
  r1=interp_nonuniform(zs,wx,z);r2=interp_nonuniform(zs,wy,z)
  fold=0
  for c,amp,w,dr in [(.120,.006,.010,.009),(.147,-.005,.009,.012),(.171,.004,.010,.013),(.205,-.002,.014,.009),(.388,.003,.013,.004)]:fold+=amp*gauss(z,c+dr*sin(a*1.2),w)
  return Vector((x+(r1+fold)*sin(a),y-(r2+fold)*cos(a),z+.004*sin(a*2)*gauss(z,.42,.04)))
 M=67;N=64;v=[];f=[];uv=[];weights=[]
 for i in range(M+1):
  z=mix(zs[0],zs[-1],i/M)
  for j in range(N):
   a=2*pi*j/N;p=calf(a,z);v.append(tuple(p));uv.append((j/N,i/M));weights.append(ankweight(p,s))
 for i in range(M):
  for j in range(N):
   a=i*N+j;b=i*N+(j+1)%N;f.append((a,b,b+N,a+N))
 f.extend([tuple(reversed(range(N))),tuple(M*N+j for j in range(N))])
 meshboot(kit+' • calf and flexed ankle leather '+s,v,f,leather,kit,s,weights,uv)
 pts=[calf(a,.420)+Vector((sin(a)*.003,-cos(a)*.003,0)) for a in np.linspace(0,2*pi,65)]
 pathmesh(kit+' • rolled cuff '+s,pts,[.006]*65,[.0045]*65,welt,kit,'boots.'+s,'shin.'+s,steps=98,n=12,normal=(0,0,1))
 for a in [-1.45,1.45]:
  pts=[calf(a,z)+Vector((sin(a)*.002,-cos(a)*.002,0)) for z in np.linspace(.185,.407,26)]
  pathmesh(kit+' • vertical quarter sewn seam '+s,pts,[.0017]*26,[.0012]*26,stitch,kit,'boots.'+s,'shin.'+s,steps=52,n=8,normal=(sin(a),-cos(a),0))
 mt=leather2 if kit=='wayfarer' else iron if kit=='oathbound' else black
 tr=brass if kit!='riftwarden' else silver
 # Convex sculpted shin guard wraps the tibia. Center keel, broad
 # chamfered surfaces and actual edge thickness read from oblique views.
 def greave(u,z):
  t=(z-.145)/(.272);w=hermite([.026,.039,.044,.048,.043,.035],t);cx=q*(.105+.002*t)
  x=cx+w*u;Y=.012-interp_nonuniform(zs,wy,z)-.008-.017*(1-abs(u))**1.2
  z+=.014*sin(pi*t)*(abs(u)**1.8)
  if kit=='riftwarden':Y-=.004*gauss(abs(u),.40,.12)*sin(pi*t)
  return Vector((x,Y,z))
 N=24;M=47;v=[];f=[];uv=[];mats=[]
 for side in (-1,1):
  for i in range(M+1):
   z=mix(.145,.417,i/M)
   for j in range(N+1):
    u=-1+2*j/N;p=greave(u,z);p.y+=side*.003;v.append(tuple(p));uv.append((j/N,i/M))
 stride=(N+1)*(M+1)
 for s0 in (0,1):
  for i in range(M):
   for j in range(N):
    a=s0*stride+i*(N+1)+j;b=a+N+1;ff=(a,a+1,b+1,b);f.append(ff if s0==0 else ff[::-1]);mats.append(0)
 for i in range(M):
  for j in [0,N]:
   a=i*(N+1)+j;b=a+N+1;f.append((a,b,b+stride,a+stride));mats.append(1)
 for i in [0,M]:
  for j in range(N):
   a=i*(N+1)+j;f.append((a,a+1,a+1+stride,a+stride));mats.append(1)
 meshboot(kit+' • sculpted convex greave '+s,v,f,mt,kit,s,'shin.'+s,uv,mats,(tr,))
 for u in [-.92,.92]:
  pts=[greave(u,z)+Vector((0,-.004,0)) for z in np.linspace(.15,.409,35)]
  pathmesh(kit+' • greave rolled edge '+s,pts,[.0027]*35,[.0019]*35,tr,kit,'boots.'+s,'shin.'+s,steps=65,n=10,normal=(0,-1,0))
 if kit!='wayfarer':
  pts=[greave(0,z)+Vector((0,-.005,0)) for z in np.linspace(.159,.403,42)]
  pathmesh(kit+' • medial forging keel '+s,pts,[.0038]*42,[.0024]*42,tr,kit,'boots.'+s,'shin.'+s,steps=75,n=12,normal=(0,-1,0))
  # shaped overlapping toe plates, each with a distinct tapered outline.
  for k,(a,b) in enumerate([(-.176,-.126),(-.136,-.097),(-.107,-.068),(-.077,-.038)]):
   N=18;M=14;v=[];f=[];uv=[];mats=[]
   for side in (0,1):
    for i in range(M+1):
     t=i/M
     for j in range(N+1):
      u=-.94+1.88*j/N;y=mix(a,b,t)+.008*abs(u)*sin(pi*t);p=shape(y,q,u)
      p.z+=.010+.004*side+.004*sin(pi*t);p.x+=u*.004*side
      v.append(tuple(p));uv.append((j/N,t))
   stride=(N+1)*(M+1)
   for s0 in (0,1):
    for i in range(M):
     for j in range(N):
      a0=s0*stride+i*(N+1)+j;b0=a0+N+1;f.append((a0,a0+1,b0+1,b0));mats.append(0)
   for i in range(M):
    for j in (0,N):
     a0=i*(N+1)+j;b0=a0+N+1;f.append((a0,b0,b0+stride,a0+stride));mats.append(1)
   for i in (0,M):
    for j in range(N):
     a0=i*(N+1)+j;f.append((a0,a0+1,a0+1+stride,a0+stride));mats.append(1)
   meshboot(kit+' • overlapping sabaton plate '+s+'.'+str(k),v,f,mt,kit,s,footweight(s),uv,mats,(tr,))
   pts=[]
   for u in np.linspace(-.88,.88,24):
    p=shape(b-.001,q,float(u));p.z+=.016;pts.append(p)
   pathmesh(kit+' • sabaton chased edge '+s+'.'+str(k),pts,[.0016]*24,[.0013]*24,tr,kit,'boots.'+s,footweight(s),steps=36,n=8,normal=(0,0,1))
   for u in [-.80,.80]:
    p=shape(mix(a,b,.67),q,u);p.z+=.017;ellipsoid(kit+' • sabaton articulation pin',p,(.0032,.0032,.0027),tr,kit,'boots.'+s,footweight(s),seg=12,rows=8)
 else:
  # Wayfarer boot has a real stitched leather quarter and opposed lacing.
  for y in [-.087,-.064,-.040,-.016]:
   A=shape(y,q,-.46);B=shape(y+.012,q,.46);A.z+=.009;B.z+=.009
   pathmesh('Wayfarer boot • crossing waxed lace '+s,[A,A.lerp(B,.5)+Vector((0,0,.004)),B],[.0019]*3,[.0016]*3,welt,kit,'boots.'+s,footweight(s),steps=16,n=8,normal=(0,0,1))
   for p in [A,B]:ellipsoid('Wayfarer boot • hammered lace eyelet',p,(.0039,.0039,.0018),tr,kit,'boots.'+s,footweight(s),seg=12,rows=8)
 # Actual calf band and low-profile buckle at the outer ankle. The band is
 # seated across the existing leg curve, with an independent pin.
 for z in ([.23,.34] if kit=='wayfarer' else [.29]):
  a=q*1.46;pts=[calf(an,z)+Vector((sin(an)*.004,-cos(an)*.004,0)) for an in np.linspace(-pi,pi,65)]
  pathmesh(kit+' • leather calf strap '+s,pts,[.003]*65,[.011]*65,welt,kit,'boots.'+s,'shin.'+s,steps=85,n=12,normal=(0,0,1))
  p=calf(a,z)+Vector((q*.007,0,0));outline=[p+Vector((0,y,dz)) for y,dz in [(-.012,-.011),(.012,-.011),(.012,.011),(-.012,.011),(-.012,-.011)]]
  pathmesh(kit+' • chased strap buckle '+s,outline,[.0027]*5,[.0023]*5,tr,kit,'boots.'+s,'shin.'+s,steps=34,n=10,normal=(q,0,0))
  pathmesh(kit+' • buckle pin '+s,[p+Vector((q*.002,-.011,0)),p+Vector((q*.003,.010,0))],[.0018]*2,[.0016]*2,tr,kit,'boots.'+s,'shin.'+s,steps=14,n=8,normal=(q,0,0))
 # Quiet stylized engraved mark follows the greave surface.
 for side in [-1,1]:
  pts=[greave(side*u,z)+Vector((0,-.005,0)) for u,z in [(.12,.286),(.29,.31),(.27,.342),(.06,.357)]]
  pathmesh(kit+' • inlaid split sun greave mark '+s,pts,[.0016,.0026,.002,.0006],[.0013]*4,soul if kit=='riftwarden' else tr,kit,'boots.'+s,'shin.'+s,steps=29,n=8,normal=(0,-1,0))
for kit in ('wayfarer','oathbound','riftwarden'):
 for q,s in [(-1,'R'),(1,'L')]:buildfoot(kit,s,q)
scene['boot_refinement']='Anatomical last, molded leather uppers, layered sole and hand-set welt sewing, compression-folded ankle, contoured shin guard, actual overlapping sabatons and bindings.'
rig.animation_data.action=bpy.data.actions['Idle • drawn weapon'];scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
