"""Slag Beetle — six jointed legs, separate curved mandibles, a sculpted molten
abdomen beneath split sintered shell plates, and real bronze shell chasing."""
from ember_kit import *
def build_beetle():
 B={'root':((0,0,0),(0,0,.10),None),'body':((0,.04,.23),(0,.04,.50),'root'),'head':((0,-.25,.26),(0,-.43,.28),'body'),'shellL':((.10,.06,.36),(.14,.34,.40),'body'),'shellR':((-.10,.06,.36),(-.14,.34,.40),'body'),'mandibleL':((.105,-.40,.224),(.155,-.60,.161),'head'),'mandibleR':((-.105,-.40,.224),(-.155,-.60,.161),'head')}
 legs={}
 for s,k in [(1,'L'),(-1,'R')]:
  for j,y in enumerate((-.24,.015,.25)):
   hip=(s*.170,y,.27);knee=(s*(.315+.028*(j==1)),y-.075+.060*j,.266+.048*(j==0));ank=(s*(.389+.035*(j==1)),y-.145+.112*j,.095);tip=(s*(.407+.035*(j==1)),ank[1]-.023,.012)
   n=k+str(j);legs[n]=(s,hip,knee,ank,tip);B['leg'+n]=(hip,knee,'body');B['shin'+n]=(knee,ank,'leg'+n);B['tip'+n]=(ank,tip,'shin'+n)
 rig=sk.make_rig('slag_beetle',B)
 # A low continuous thorax and six distinct lateral socket surfaces.
 path('sculpted ventral beetle body',[(0,-.32,.245),(0,-.19,.258),(0,.06,.235),(0,.34,.22),(0,.47,.245)],[.093,.192,.226,.200,.058],[.09,.116,.107,.103,.061],COAL(),'#704953','body',steps=56,n=48,normal=(0,0,1),relief=.045,paint=palette)
 # Living lava abdomen, actual surface exposed through the gaps rather than
 # an emissive line floating over a solid shell. Bottom and top are closed.
 # Surface parameterization follows the real abdominal taper and produces
 # thick overlapping elliptical wing-case tiles with cut irregular edges.
 def surface(t,p,extra=0):
  y=-.31+.80*t;q=max(.01,sin(pi*t))**.62
  rx=(.329+.035*sin(t*pi))*q;rz=(.338+.019*cos(t*pi))*max(.01,sin(pi*t))**.59
  center=.262+.025*sin(pi*t)
  return Vector(((rx+extra)*sin(p),y,center+(rz+extra)*cos(p)))
 # The core shares the shell's actual parameterization and sits inside
 # it by a measured radial margin. Warm pigment is restricted to the
 # dorsal fissure surface; the underside remains a dark abdomen.
 V=[];F=[];C=[];UV=[];N=64;M=68
 for j in range(M+1):
  t=.015+.970*j/M
  for i in range(N):
   a=2*pi*i/N;v=surface(t,a,-.032)
   if cos(a)<0:v.z=.265+(v.z-.265)*.27
   V.append(v);UV.append((i/N,t))
   hot=max(0,cos(a))**.58
   C.append(grade(mix('#36242e','#fb730d',hot),.74+.24*sin(t*12+a*4)**2))
 for j in range(M):
  for i in range(N):
   a=j*N+i;b=j*N+(i+1)%N;F.append((a,b,b+N,a+N))
 F.extend((tuple(reversed(range(N))),tuple(M*N+i for i in range(N))))
 mesh('contained molten dorsal abdomen',V,F,GLOW(),'body',C,UV,closed=True)
 def tile(name,s,t0,t1,p0,p1,bone,base,seed,bronze=False):
  nx,ny=25,25;V=[];C=[];W=[];UV=[];F=[];kernel=random.Random(seed)
  # Authored break curves carry different irregular shapes in each tile.
  co=(kernel.uniform(-1,1),kernel.uniform(-1,1),kernel.uniform(-1,1))
  for side in (-1,1):
   for j in range(ny+1):
    v=j/ny
    for i in range(nx+1):
     u=i/nx
     t=t0+(t1-t0)*v+(.009*sin(u*3.6+seed)+.006*sin(u*9.2+co[0]))*(.35+.65*abs(2*v-1))
     p=s*(p0+(p1-p0)*u+(.028*sin(v*4.9+co[1])+.010*sin(v*10.3+co[2]))*(.35+.65*abs(2*u-1)))
     bevel=clamp(min(u,1-u,v,1-v)*8);crest=.041*max(0,1-abs(2.1*u-1.0)-.45*abs(2.0*v-1.0))*(.82+.18*cos(seed))+.008*sin(pi*v)*sin(pi*u)
     ext=(.009+.017*bevel+crest+(.031 if bronze else 0)) if side>0 else (-.009+(.021 if bronze else 0))
     q=surface(t,p,ext);V.append(q);UV.append((u,v));W.append({bone:1})
     paint=mix(base,'#be875f',.14*(1-bevel)+.07*max(0,sin(u*12+v*3)))
     C.append(grade(paint,(.65+.33*bevel+.38*gauss(u,.29,.24)+.12*sin(v*13+u*7)) if side>0 else .46))
  stride=(nx+1)*(ny+1)
  for k in (0,1):
   for j in range(ny):
    for i in range(nx):
     a=k*stride+j*(nx+1)+i;b=a+nx+1;f=(a,a+1,b+1,b);F.append(f if k==0 else f[::-1])
  for j in range(ny):
   for i in (0,nx):
    a=j*(nx+1)+i;b=a+nx+1;F.append((a,b,b+stride,a+stride))
  for j in (0,ny):
   for i in range(nx):
    a=j*(nx+1)+i;F.append((a,a+1,a+1+stride,a+stride))
  return mesh(name,V,F,BRONZE() if bronze else OBSIDIAN(),W,C,UV,closed=True,smooth_face=True)
 for s,k in [(1,'L'),(-1,'R')]:
  bone='shell'+k
  # The armor is a distinct original cast carapace, with irregular breaks
  # and an asymmetric molten axial division.
  for j,(a,b) in enumerate(((.100,.296),(.319,.488),(.509,.665),(.683,.910))):
   tile('fractured dorsal shell scute '+k+str(j),s,a,b,.035,1.09,bone,('#544252','#48384d','#604454','#503b50')[j],71+j*11+s)
   # Interlocking side tiles curve around the lower abdomen.
   tile('overlapping side shell tile '+k+str(j),s,a+.015,b-.006,1.12,1.47,bone,('#4e394b','#5e4352','#543c50','#4c3a4c')[j],113+j*13+s)
  # Actual narrower metal strips follow native shell curvature.
  tile('thick chased bronze front arch '+k,s,.112,.171,.07,1.30,bone,'#b88a56',191+s,bronze=True)
  tile('thick chased bronze flank arch '+k,s,.387,.447,.88,1.48,bone,'#ba8958',227+s,bronze=True)
  tile('thick chased lower shell rim '+k,s,.45,.868,1.40,1.52,bone,'#b38456',257+s,bronze=True)
  # Curled ornament is raised metal physically placed onto shell surfaces.
  for ct,cp in ((.44,1.22),(.66,1.27),(.79,1.31)):
   pts=[]
   for j in range(38):
    u=j/37;a=2.0*pi*u;radius=(1-u)*.8+.2
    pts.append(surface(ct+.071*radius*cos(a),s*(cp+.135*radius*sin(a)),.037))
   path('cast shell scroll '+k+str(ct),pts,[.007]*len(pts),[.005]*len(pts),BRONZE(),'#c0905a',bone,steps=45,n=9,normal=(s*.8,0,.5),relief=.02)
  # A sharp and readable forehead with side-mounted eyes.
  path('long segmented beetle leg socket '+k,[(s*.125,-.23,.25),(s*.16,-.065,.23),(s*.167,.10,.22),(s*.131,.30,.22)],[.047,.056,.049,.031],[.048,.046,.044,.027],COAL(),'#73515a','body',steps=37,n=23,normal=(s,0,.25),relief=.035)
 # Head sculpt with forward jaw articulation and actual armored eyes.
 head=path('sculpted beetle head',[(0,-.203,.270),(0,-.30,.265),(0,-.375,.216),(0,-.43,.174)],[.106,.161,.122,.058],[.095,.128,.081,.044],COAL(),'#78535d','head',steps=43,n=40,normal=(0,0,1),relief=.045,paint=palette)
 front_tile('central angular beetle brow crest',head,[(-.064,.379),(.015,.397),(.074,.362),(.060,.303),(0,.244),(-.060,.303)],'head','#795862',.030)
 for s,k in [(1,'L'),(-1,'R')]:
  front_tile('fitted beetle cheek plate '+k,head,[(s*.10,.313),(s*.148,.282),(s*.138,.229),(s*.072,.189),(s*.037,.217),(s*.067,.271)],'head','#76545e',.021)
  center=Vector((s*.108,-.419,.284));start=len(sk.PARTS)
  almond_optic('slag beetle orange optic '+k,.049,.025,'head',angle=s*.31)
  R=Matrix.Rotation(s*.37,3,'Z')
  for ob in sk.PARTS[start:]:
   for v in ob.data.vertices:v.co=center+R@v.co
   ob.data.update()
  shell_plate('forehead angular obsidian face plate '+k,[(s*.012,-.305,.401),(s*.097,-.278,.372),(s*.147,-.334,.308),(s*.109,-.386,.278),(s*.044,-.414,.224),(s*.017,-.389,.307)],(s*.38,-.52,.70),'head',base='#795962',depth=.029,trim=True)
  bone='mandible'+k
  # A true curved jaw line, including a second cutting tooth and thick
  # bronze outer cutting edge. This is posed by its own joint.
  pts=[(s*.091,-.385,.228),(s*.166,-.437,.191),(s*.207,-.514,.137),(s*.179,-.593,.086),(s*.110,-.629,.065),(s*.080,-.607,.058)]
  ellipsoid('articulated mandibular pivot '+k,(s*.106,-.395,.228),(.043,.043,.040),OBSIDIAN(),'#815861',bone,n=24,m=16)
  rimmed_plate('curved blade-like outer beetle mandible '+k,[(s*.087,-.396,.254),(s*.177,-.424,.239),(s*.210,-.477,.197),(s*.222,-.528,.147),(s*.174,-.590,.104),(s*.108,-.630,.063),(s*.144,-.562,.129),(s*.166,-.514,.185),(s*.139,-.477,.223)],(s*.38,-.32,.83),bone,base='#805660',depth=.046,accent='#bb8956',rim=.22)
  path('cast bronze mandible cutting edge '+k,[(s*.105,-.405,.216),(s*.173,-.447,.190),(s*.217,-.516,.147),(s*.188,-.584,.105),(s*.104,-.625,.066)],[.022,.024,.020,.013,.0015],[.012,.014,.013,.009,.001],BRONZE(),'#b98b59',bone,steps=35,n=17,normal=(s*.5,-.35,.7),relief=.022)
  path('inward mandible auxiliary tooth '+k,[(s*.17,-.514,.145),(s*.115,-.541,.137),(s*.090,-.531,.154)],[.023,.019,.0013],[.021,.014,.0011],BONE(),'#a77a50',bone,steps=22,n=15,normal=(0,-.8,.5),relief=.035)
  # Short angled antenna tipped with glowing ember.
  path('jointed beetle antenna '+k,[(s*.091,-.291,.372),(s*.172,-.305,.400),(s*.202,-.350,.408)],[.015,.012,.002],[.014,.011,.002],COAL(),'#835960','head',steps=19,n=12,normal=(0,0,1),relief=.03)
 for name,(s,a,b,c,d) in legs.items():
  path('actual flexing segmented arthropod limb '+name,[a,Vector(a).lerp(Vector(b),.41),b,Vector(b).lerp(Vector(c),.48),c,d],[.041,.047,.038,.039,.024,.009],[.038,.040,.034,.035,.019,.007],COAL(),'#73515a',lambda v,t:mixbone('leg'+name,'shin'+name,(t-.28)/.48) if t<.84 else mixbone('shin'+name,'tip'+name,(t-.84)/.16),steps=43,n=23,normal=(s*.75,0,1),relief=.047,paint=palette)
  B0=Vector(b);C=Vector(c);M=B0.lerp(C,.42);E=B0.lerp(C,.93)
  rimmed_plate('beetle angular bronze-edged tibia '+name,[B0+Vector((s*.020,-.023,.023)),M+Vector((s*.035,-.025,.012)),E+Vector((s*.020,-.012,-.012)),E+Vector((-s*.019,-.023,.005)),M+Vector((-s*.020,-.026,.016))],(s*.53,-.55,.6),'shin'+name,base='#76535d',depth=.020,accent='#ad7a4d',rim=.21)
  path('pointed arthropod foot spike '+name,[c,Vector(c).lerp(Vector(d),.55),d],[.020,.016,.0012],[.017,.013,.001],BONE(),'#b28b5f','tip'+name,steps=19,n=12,normal=(0,-1,.5),relief=.035)
  ellipsoid('round real leg articulation '+name,b,(.037,.036,.036),COAL(),'#825f60','leg'+name,n=18,m=12)
 def idle(i,t):
  a=2*pi*t;pose(rig,'body',(.028*sin(a),0,.025*sin(a)),location=(0,0,.012*sin(a)));pose(rig,'head',(.07*sin(a),0,.025*cos(a)))
  for k,s in [('L',1),('R',-1)]:
   pose(rig,'shell'+k,(0,s*.018*sin(a),s*.014*sin(a)));pose(rig,'mandible'+k,(0,0,s*.045*sin(2*a)))
 def travel(i,t):
  a=2*pi*t;pose(rig,'body',(.037*sin(2*a),0,.025*sin(a)),location=(0,0,.025*abs(sin(a))));pose(rig,'head',(.046*cos(a*2),0,0))
  for name,(s,*_) in legs.items():
   j=int(name[-1]);w=sin(a+(pi if (j+(0 if s>0 else 1))%2 else 0));pose(rig,'leg'+name,(.24*w,0,s*.22*w));pose(rig,'shin'+name,(-.34*max(0,w),0,-s*.07*w));pose(rig,'tip'+name,(.16*max(0,w),0,0))
 def attack(i,t):
  a=sin(pi*t);hit=sin(pi*clamp((t-.32)/.58));pose(rig,'body',(-.07*a+.19*hit,0,0),location=(0,-.04*hit,.025*a));pose(rig,'head',(.15*a-.26*hit,0,0))
  for k,s in [('L',1),('R',-1)]:
   pose(rig,'mandible'+k,(.15*a,0,s*(.43*a-.57*hit)));pose(rig,'shell'+k,(0,s*.12*a,s*.07*a))
  for name,(s,*_) in legs.items():pose(rig,'leg'+name,(-.10*a+.16*hit,0,-s*.09*a))
 tracks(rig,idle,travel,attack);return rig
