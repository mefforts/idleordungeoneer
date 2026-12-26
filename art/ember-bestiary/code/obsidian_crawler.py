"""Obsidian Crawler — original volcanic arachnid with eight articulated legs,
two independently operating closeable pincers and a five-segment stinger."""
from ember_kit import *
def build_crawler():
 B={'root':((0,0,0),(0,0,.12),None),'body':((0,.07,.255),(0,-.22,.27),'root'),'head':((0,-.22,.27),(0,-.40,.25),'body')}
 tail=[Vector(p) for p in [(0,.35,.26),(0,.57,.37),(0,.68,.61),(.013,.58,.86),(.016,.32,1.04),(.004,.075,1.02),(-.010,-.068,.85)]]
 for j in range(6):B['tail'+str(j)]=(tail[j],tail[j+1],'body' if j==0 else 'tail'+str(j-1))
 L={}
 for s,k in [(1,'L'),(-1,'R')]:
  for j,y in enumerate((-.24,-.07,.12,.29)):
   a=(s*(.138+.022*(j%2)),y,.245);b=(s*(.315+.027*(j==2)),y-.060+j*.035,.322-.018*j);c=(s*(.403+.018*(j==1)),y-.16+j*.090,.111);d=(s*(.416+.018*(j==1)),c[1]-.025,.009)
   n=k+str(j);L[n]=(s,a,b,c,d);B['leg'+n]=(a,b,'body');B['shin'+n]=(b,c,'leg'+n);B['tip'+n]=(c,d,'shin'+n)
  a=(s*.121,-.263,.255);b=(s*.245,-.400,.218);c=(s*.310,-.530,.185);d=(s*.338,-.684,.144)
  B['clawarm'+k]=(a,b,'head');B['clawfore'+k]=(b,c,'clawarm'+k);B['claw'+k]=(c,d,'clawfore'+k);B['pincer'+k]=((s*.269,-.673,.148),(s*.225,-.819,.063),'claw'+k)
 rig=sk.make_rig('obsidian_crawler',B)
 # Low pointed cephalothorax, actual individual abdomen joints and molten
 # fissure surfaces, not the rounded beetle silhouette.
 body=path('continuous arachnid thorax and abdomen',[(0,-.37,.252),(0,-.22,.265),(0,-.04,.270),(0,.18,.246),(0,.31,.235),(0,.405,.255)],[.078,.166,.225,.195,.151,.055],[.065,.119,.156,.117,.105,.047],COAL(),'#694c58','body',steps=65,n=49,normal=(0,0,1),relief=.049,paint=palette)
 faults=[]
 for side in (-1,1):
  faults.extend([
   ([(side*.16,-.27,.31),(side*.201,-.08,.35),(side*.169,.04,.29),(side*.14,.16,.27)],(side,0,.2),.017,.008,True),
   ([(side*.07,-.17,.391),(side*.10,-.04,.409),(side*.028,.07,.389)],(0,0,1),.013,.007,True),
   ([(side*.10,.12,.356),(side*.145,.20,.318),(side*.12,.298,.30)],(side*.35,0,1),.010,.006,True)])
 carve_channels(body,faults)
 # Deliberately low bright core visible between overlaid shield-shaped plates.
 for j,(y,w,z) in enumerate(((-.18,.145,.369),(.015,.190,.401),(.188,.171,.355),(.31,.118,.331))):
  hot_vein('crawler dorsal molten cross seam '+str(j),[(-w*.76,y+.03,z-.051),(-w*.40,y+.018,z-.003),(0,y,z+.009),(w*.44,y+.028,z-.006),(w*.79,y+.042,z-.051)],.012,'body','#ff6719')
  # The shell tiles are seated onto the actual dorsal anatomy.
  from mathutils.bvhtree import BVHTree
  tree=BVHTree.FromPolygons([v.co for v in body.data.vertices],[tuple(p.vertices) for p in body.data.polygons])
  outline=[(-w*.90,y-.060),(-w*.54,y-.088),(0,y-.045),(w*.55,y-.086),(w*.90,y-.052),(w*.84,y+.085),(0,y+.113),(-w*.85,y+.085)]
  points=[]
  for x,yy in outline:
   h,n,i,d=tree.ray_cast(Vector((x,yy,1.2)),Vector((0,0,-1)),2)
   if h is None:h,n,i,d=tree.find_nearest(Vector((x,yy,z)))
   points.append(h+Vector((0,0,.004)))
  rimmed_plate('crawler seated dorsal obsidian shield '+str(j),points,(0,0,1),'body',base=('#49394e','#594254','#443549','#513c50')[j],depth=.035,accent='#ae7b4f',rim=.15)
  # Two pointed forward-facing crest ridges make the shell silhouette
  # asymmetric rather than an interchangeable row of spheres.
  for s in (-1,1):
   c=Vector((s*w*.56,y,z-.011));p0=c+Vector((-s*.035,-.038,-.008));p1=c+Vector((s*.041,-.035,-.017));p2=c+Vector((s*.050,.045,-.024));p3=c+Vector((-s*.021,.051,-.017))
   shell_plate('small swept crawler carapace fang '+str(j)+str(s),[p0,p1,p2,p3],(s*.35,0,.94),'body',base='#74525d',depth=.020,crest=c+Vector((0,-.02,.047+.013*(j%2))))
 for s,k in [(1,'L'),(-1,'R')]:
  for j,(y,z) in enumerate(((-.17,.325),(.012,.351),(.171,.316),(.298,.302))):
   fitted_side_plate('crawler fitted side armor '+k+str(j),body,[(y-.055,z+.03),(y+.030,z+.034),(y+.096,z-.016),(y+.062,z-.079),(y-.018,z-.063)],s,'body',base='#785760',depth=.033,accent='#b18053',edge=.18)
 # Angular front head and furious eye wedge. Actual head bone moves alone.
 skull=path('tapered arachnid head',[(0,-.21,.264),(0,-.31,.272),(0,-.395,.215),(0,-.465,.178)],[.104,.151,.097,.030],[.079,.111,.071,.03],COAL(),'#72515a','head',steps=42,n=40,normal=(0,0,1),relief=.037,paint=palette)
 front_tile('sharply sculpted crawler face central spear',skull,[(-.057,.356),(.006,.375),(.069,.339),(.055,.279),(0,.191),(-.048,.268)],'head','#80626b',.033)
 for s,k in [(1,'L'),(-1,'R')]:
  center=Vector((s*.104,-.403,.273));start=len(sk.PARTS)
  almond_optic('crawler furious orange optic '+k,.045,.024,'head',angle=s*.34)
  R=Matrix.Rotation(s*.30,3,'Z')
  for ob in sk.PARTS[start:]:
   for v in ob.data.vertices:v.co=center+R@v.co
   ob.data.update()
  front_tile('crawler sharp angular cheek '+k,skull,[(s*.141,.320),(s*.146,.267),(s*.098,.217),(s*.040,.196),(s*.072,.257)],'head','#775560',.027)
  path('crawler small venom fang '+k,[(s*.065,-.421,.202),(s*.075,-.467,.162),(s*.044,-.490,.134)],[.024,.017,.0011],[.020,.014,.001],BONE(),'#b18a58','head',steps=22,n=16,normal=(0,-1,.4),relief=.035)
  hot_vein('crawler side cheek molten furrow '+k,[(s*.06,-.429,.235),(s*.079,-.411,.252),(s*.099,-.392,.274)],.008,'head','#f86216')
  # Actual complete articulated pincer arm through elbow and wrist.
  a,b=B['clawarm'+k][:2];c=B['clawfore'+k][1];d=B['claw'+k][1]
  path('continuous muscular pincer forearm '+k,[a,Vector(a).lerp(Vector(b),.5),b,Vector(b).lerp(Vector(c),.55),c],[.055,.068,.049,.059,.052],[.048,.055,.041,.045,.041],COAL(),'#75535c',lambda v,t:mixbone('clawarm'+k,'clawfore'+k,(t-.31)/.65),steps=45,n=28,normal=(s*.45,-.35,.7),relief=.045,paint=palette)
  # Sculpted palm, separately hinged inner cutting blade, physically borne
  # by a real rounded joint. Bronze frames provide a visual hierarchy.
  bone='claw'+k
  path('heavy shaped pincer palm '+k,[c,(s*.324,-.601,.179),(s*.338,-.669,.146)],[.060,.104,.085],[.051,.079,.054],OBSIDIAN(),'#79535c',bone,steps=33,n=32,normal=(0,0,1),relief=.035)
  rimmed_plate('armored pincer palm '+k,[(s*.242,-.536,.222),(s*.329,-.532,.241),(s*.411,-.585,.206),(s*.424,-.670,.161),(s*.356,-.716,.128),(s*.275,-.682,.160),(s*.235,-.611,.205)],(s*.20,-.16,.96),bone,base='#594153',depth=.038,accent='#bd8c55',rim=.19)
  ellipsoid('actual round pincer hinge '+k,(s*.269,-.673,.148),(.048,.044,.045),BRONZE(),'#b98958',bone,n=24,m=16)
  # Broad sickle-shaped stationary claw with a deliberately notched upper
  # cutting edge. A matching articulated inner jaw closes against it.
  o=[(s*.387,-.639,.182),(s*.445,-.682,.158),(s*.447,-.752,.118),(s*.408,-.827,.073),(s*.346,-.880,.028),(s*.299,-.883,.018),(s*.366,-.814,.078),(s*.379,-.771,.118),(s*.342,-.740,.151)]
  rimmed_plate('large outer curved obsidian sickle '+k,o,(s*.31,-.13,.91),bone,base='#594352',depth=.054,accent='#b98454',rim=.18)
  ib='pincer'+k
  o2=[(s*.265,-.647,.184),(s*.208,-.695,.170),(s*.182,-.754,.127),(s*.200,-.806,.090),(s*.266,-.848,.043),(s*.293,-.849,.024),(s*.238,-.797,.094),(s*.244,-.758,.133),(s*.292,-.715,.158)]
  rimmed_plate('moving inner obsidian sickle '+k,o2,(s*.20,-.16,.95),ib,base='#4b3a4e',depth=.049,accent='#b98755',rim=.19)
  for j in range(2):
   x=s*(.354+.013*j);y=-.737-.036*j;z=.137-.024*j
   path('inner jagged outer claw tooth '+k+str(j),[(x,y,z),(x-s*.044,y-.008,z-.018),(x-s*.057,y+.010,z-.016)],[.024,.013,.0012],[.021,.012,.001],BONE(),'#ac7950',bone,steps=15,n=13,normal=(0,-1,.7),relief=.025)
  hot_vein('crawler glowing pincer central crack '+k,[(s*.293,-.565,.240),(s*.329,-.611,.256),(s*.353,-.659,.233)],.009,bone,'#ff701b')
 for n,(s,a,b,c,d) in L.items():
  path('jointed crawler leg '+n,[a,Vector(a).lerp(Vector(b),.42),b,Vector(b).lerp(Vector(c),.47),c,d],[.035,.041,.032,.035,.019,.0065],[.033,.036,.030,.030,.017,.0045],COAL(),'#76535d',lambda v,t:mixbone('leg'+n,'shin'+n,(t-.28)/.46) if t<.84 else mixbone('shin'+n,'tip'+n,(t-.84)/.16),steps=43,n=23,normal=(s*.57,-.31,.72),relief=.046,paint=palette)
  ellipsoid('actual joint capsule '+n,b,(.037,.035,.039),COAL(),'#946760','leg'+n,n=20,m=13)
  B0=Vector(b);C=Vector(c);M=B0.lerp(C,.40);E=B0.lerp(C,.94)
  rimmed_plate('flared articulated shin blade '+n,[B0+Vector((s*.025,-.021,.025)),M+Vector((s*.036,-.023,.014)),E+Vector((s*.019,-.015,-.014)),E+Vector((-s*.014,-.020,.006)),M+Vector((-s*.025,-.022,.016))],(s*.50,-.56,.66),'shin'+n,base='#79565f',depth=.025,accent='#b78251',rim=.18)
  path('tapered pointed leg tip '+n,[c,Vector(c).lerp(Vector(d),.47),d],[.016,.012,.0012],[.015,.011,.001],BONE(),'#a97b50','tip'+n,steps=19,n=12,normal=(0,-1,.5),relief=.027)
 # Native multi-joint tail. Each shell segment is formed along the actual
 # segment direction and exposes a tiny glowing flexion joint between plates.
 radii=[.116,.102,.091,.084,.073,.055,.020]
 for j in range(6):
  a,b=tail[j],tail[j+1];tg=(b-a).normalized();N=Vector((0,0,1))-tg*tg.z
  if N.length<.08:N=Vector((0,-1,0))-tg*tg.dot(Vector((0,-1,0)))
  N.normalize();A=tg.cross(N).normalized();bone='tail'+str(j)
  w=radii[j];end=radii[j+1]
  # The warm inner connection is actually contained within the segmented armor.
  path('contained glowing tail articulation '+str(j),[a,a.lerp(b,.20),a.lerp(b,.72),b],[w*.79,w*.84,end*.83,end*.75],[w*.67,w*.76,end*.75,end*.61],GLOW(),'#f15d10',bone,steps=27,n=22,normal=N,relief=.03)
  # A true angular shell, not a rounded tube. Each cross section has
  # distinct planes with small beveled facets and a sweeping distal point.
  V=[];F=[];C=[];UV=[];Ns=12
  rows=[(.025,.84,.79),(.12,1.08,.95),(.37,1.13,1.01),(.69,.97,.90),(.935,.79,.75)]
  for j0,(t,fw,fh) in enumerate(rows):
   c=a.lerp(b,t);rr=w*(1-t)+end*t
   for i0 in range(Ns):
    ang=2*pi*i0/Ns;ca,sa=cos(ang),sin(ang)
    # Broad chiseled dorsum and two angular side faces.
    nx=math.copysign(abs(ca)**.80,ca);ny=math.copysign(abs(sa)**.83,sa)
    q=c+A*rr*fw*nx+N*rr*fh*ny
    if sa>.54:q+=tg*(.043*sa*(t**3))
    V.append(q);UV.append((i0/Ns,t))
    pigment=mix('#3b3045','#815664',.18+.35*max(0,sa)+.12*sin(i0*1.9+j0))
    C.append(grade(pigment,(.63 if j0 in (0,4) else .98)+.11*max(0,sa)))
  for r0 in range(len(rows)-1):
   for i0 in range(Ns):
    ii=r0*Ns+i0;jj=r0*Ns+(i0+1)%Ns;F.append((ii,jj,jj+Ns,ii+Ns))
  F.extend([tuple(reversed(range(Ns))),tuple((len(rows)-1)*Ns+i for i in range(Ns))])
  ob=mesh('faceted articulated tail shell '+str(j),V,F,OBSIDIAN(),bone,C,UV,closed=True,smooth_face=True)
  if hasattr(ob.data,'set_sharp_from_angle'):ob.data.set_sharp_from_angle(angle=math.radians(41))
  # A true overlapping cast bronze edge tracing the large dorsal facets,
  # carefully seated at the segment skin surface instead of buried.
  c=a.lerp(b,.79);rw=w*.21+end*.79
  ring=[c+A*rw*.93*cos(k*pi/22)+N*rw*.89*sin(k*pi/22)+tg*.025*sin(k*pi/22) for k in range(23)]
  path('tail seated chased bronze rim '+str(j),ring,[.006]*23,[.004]*23,BRONZE(),'#b78958',bone,steps=35,n=10,normal=tg,relief=.020)
 # The final sword-like tail hook is a separate closed pointed sting.
 pts=[tail[-2],tail[-2].lerp(tail[-1],.52),tail[-1],tail[-1]+Vector((0,-.044,-.077))]
 path('final hooked crystalline glowing stinger',pts,[.053,.050,.031,.0013],[.048,.043,.025,.0010],HOT(),'#ff8716','tail5',steps=39,n=26,normal=(0,0,1),relief=.08)
 def profile(v):
  x,y,z=v;f=smooth((-y-.51)/.32)
  s=1 if x>=0 else -1
  if abs(x)>.15:
   x+=s*.055*f;y-=.055*f
  return Vector((x,y,z))
 warp_rig_geometry(rig,profile)
 def idle(i,t):
  a=2*pi*t;pose(rig,'body',(.022*sin(a),0,.018*sin(a)),location=(0,0,.009*sin(a)));pose(rig,'head',(.042*cos(a),0,.03*sin(a)))
  for j in range(6):pose(rig,'tail'+str(j),(.050*sin(a-j*.28),.045*cos(a-j*.29),.075*sin(a-j*.42)))
  for k,s in [('L',1),('R',-1)]:pose(rig,'clawarm'+k,(.035*sin(a),0,s*.035*cos(a)));pose(rig,'pincer'+k,(0,0,s*.10*sin(a*2)))
 def travel(i,t):
  a=2*pi*t;pose(rig,'body',(.035*sin(2*a),0,.030*sin(a)),location=(0,0,.025*abs(sin(a))));pose(rig,'head',(.034*cos(a),0,.025*sin(a)))
  for n,(s,*_) in L.items():
   j=int(n[-1]);w=sin(a+(pi if (j+(0 if s>0 else 1))%2 else 0))
   pose(rig,'leg'+n,(.22*w,0,s*.22*w));pose(rig,'shin'+n,(-.30*max(0,w),0,-s*.08*w));pose(rig,'tip'+n,(.15*max(0,w),0,0))
  for j in range(6):pose(rig,'tail'+str(j),(.08*sin(a-j*.34),0,.10*sin(a-j*.44)))
  for k,s in [('L',1),('R',-1)]:pose(rig,'clawarm'+k,(.09*s*sin(a),0,s*.06*sin(a)));pose(rig,'clawfore'+k,(.08*cos(a),0,0));pose(rig,'pincer'+k,(0,0,s*.05*sin(a)))
 def attack(i,t):
  a=sin(pi*t);hit=sin(pi*clamp((t-.30)/.63));pose(rig,'body',(-.095*a+.12*hit,0,0),location=(0,-.050*hit,-.01*a));pose(rig,'head',(.11*a-.27*hit,0,0))
  for j in range(6):pose(rig,'tail'+str(j),(.16*a-.24*hit*(.25+.15*j),.05*a,.10*a))
  for k,s in [('L',1),('R',-1)]:pose(rig,'clawarm'+k,(-.16*a+.24*hit,0,s*.18*a));pose(rig,'clawfore'+k,(.19*a-.23*hit,0,-s*.12*a));pose(rig,'pincer'+k,(0,0,s*(.27*a-.52*hit)))
 tracks(rig,idle,travel,attack);return rig
