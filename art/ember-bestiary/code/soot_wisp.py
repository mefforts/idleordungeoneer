"""Soot Wisp — an original mournful ceramic fire spirit with a sculpted floating
mask, actual luminous core, and individually weighted twisting ash ribbons."""
from ember_kit import *
def ash_ribbon(name,points,widths,twist,weights,seed=4,hot_edge=False):
 pts=[Vector(p) for p in points];nx,ny=18,62;V=[];F=[];C=[];W=[];UV=[];prev=None
 for side in (-1,1):
  for j in range(ny+1):
   t=j/ny;center=sk.cat(pts,t);tangent=(sk.cat(pts,min(1,t+.004))-sk.cat(pts,max(0,t-.004))).normalized()
   N=Vector((0,-1,0));N=(N-tangent*N.dot(tangent))
   if N.length<.04:N=Vector((0,0,1))-tangent*tangent.z
   N.normalize();A=tangent.cross(N).normalized()
   ang=sk.cat(twist,t);R=Matrix.Rotation(ang,3,tangent);N=R@N;A=R@A
   w=max(.001,sk.cat(widths,t));thickness=.0045+.006*w
   for i in range(nx+1):
    u=-1+2*i/nx;tear=.033*(.45+.55*abs(u))*(sin(t*41+seed+u*2)**2)*sin(pi*t)**2
    q=center+A*(u*w*(1-tear)) + N*(side*thickness+.018*cos(u*4+t*5)*sin(pi*t)+.012*sin(u*9-t*4)*sin(pi*t))
    V.append(q);UV.append((i/nx,t));paint=mix('#2f263b','#8a575d',.12+.34*gauss(t,.36,.38)+.18*abs(u))
    if hot_edge:paint=mix(paint,'#e67e37',max(0,abs(u)-.78)*.9*gauss(t,.51,.36))
    C.append(grade(paint,.77+.29*(1-abs(u))+.14*sin(t*13+u*5)+(0.10 if side<0 else 0)))
    W.append(weights(q,t) if callable(weights) else {weights:1})
 stride=(nx+1)*(ny+1)
 for s in (0,1):
  for j in range(ny):
   for i in range(nx):
    a=s*stride+j*(nx+1)+i;b=a+nx+1;f=(a,a+1,b+1,b);F.append(f if s==0 else f[::-1])
 for j in range(ny):
  for i in (0,nx):
   a=j*(nx+1)+i;b=a+nx+1;F.append((a,b,b+stride,a+stride))
 for j in (0,ny):
  for i in range(nx):
   a=j*(nx+1)+i;F.append((a,a+1,a+1+stride,a+stride))
 return mesh(name,V,F,OBSIDIAN(),W,C,UV,closed=True)
def build_wisp():
 B={'root':((0,0,0),(0,0,.10),None),'hover':((0,0,.60),(0,0,1.0),'root'),'mask':((0,-.12,.85),(0,-.15,1.16),'hover'),'coil1':((0,.06,.80),(-.075,.04,.57),'hover'),'coil2':((-.075,.04,.57),(.10,.04,.31),'coil1'),'coil3':((.10,.04,.31),(-.02,.05,.08),'coil2'),'mantleL':((.11,.03,.91),(.24,-.025,.55),'hover'),'mantleR':((-.11,.03,.91),(-.24,-.03,.55),'hover'),'crestL':((.075,.055,1.1),(.16,.07,1.37),'hover'),'crestR':((-.075,.055,1.1),(-.16,.07,1.37),'hover')}
 rig=sk.make_rig('soot_wisp',B)
 # Core is warm flowing plasma, tapering into the trailing ember.
 path('sculpted luminous core',[(0,.015,1.16),(0,.04,.98),(.018,.055,.78),(-.075,.047,.60),(.005,.03,.45),(.11,.04,.29),(-.005,.045,.12)],[.043,.154,.144,.107,.072,.048,.002],[.032,.116,.109,.083,.056,.036,.002],GLOW(),'#f65f14',lambda v,t:mixbone('hover','coil1',(t-.20)/.41) if t<.61 else mixbone('coil1','coil2',(t-.61)/.24) if t<.85 else mixbone('coil2','coil3',(t-.85)/.15),steps=85,n=36,normal=(0,-1,0),relief=.12,paint=lambda v,a,t,g:grade(mix('#d33f08','#ff9c13',.26+.50*max(0,cos(a))+.13*sin(t*18)),.89+.21*(1-g)))
 # Ashen sculpted head below the mourning mask. True taper around face.
 skull=loft('sculpted ash skull mantle',[(.735,0,.023,.047,.055),(.80,0,.014,.118,.097),(.90,0,.008,.187,.148),(1.02,0,.026,.189,.162),(1.10,0,.043,.155,.134),(1.167,0,.067,.095,.079),(1.19,0,.07,.022,.024)],COAL(),'#78515d','mask',n=50,m=39,relief=.04,paint=palette)
 # Mask made from multiple thick ceramic plates and a sharp lower point.
 # Separate eye sockets remain open, not pasted bright spots.
 front_tile('mourning mask sculpted central forehead',skull,[(-.085,1.158),(-.012,1.177),(.070,1.165),(.118,1.115),(.073,1.052),(.035,.999),(0,.919),(-.034,.994),(-.085,1.045),(-.126,1.110)],'mask','#d0ac8b',.032,material=BONE)
 for s,k in [(1,'L'),(-1,'R')]:
  front_tile('ceramic mourning wisp cheek '+k,skull,[(s*.128,1.114),(s*.173,1.077),(s*.178,.975),(s*.133,.872),(s*.071,.802),(s*.019,.762),(s*.049,.875),(s*.086,.924),(s*.136,.962)],'mask','#c4a084',.046,material=BONE)
  front_tile('upper curved ceramic eye lid '+k,skull,[(s*.041,1.039),(s*.077,1.076),(s*.144,1.109),(s*.153,1.068),(s*.112,1.020),(s*.065,.986)],'mask','#c7a17c',.036,material=BONE)
  eye=Vector((s*.092,-.164,.977));start=len(sk.PARTS)
  # The mask's tilted apertures and glowing iris suggest sorrow, not anger.
  almond_optic('wisp mournful ember eye '+k,.048,.036,'mask',angle=s*-.49)
  R=Matrix.Rotation(s*.22,3,'Z')
  for ob in sk.PARTS[start:]:
   for v in ob.data.vertices:v.co=eye+R@v.co
   ob.data.update()
  # Secondary pointed ceramic side lobe and ancient bronze cast brow scroll.
  shell_plate('side sculpted ceramic mask flange '+k,[(s*.142,.003,1.125),(s*.193,.031,1.155),(s*.201,-.018,1.018),(s*.167,-.066,.925),(s*.132,-.081,.979)],(s*.83,-.31,.18),'mask',material=BONE,base='#b98f71',depth=.024)
  pts=[]
  for j in range(30):
   a=j/29*1.64*pi;r=1-.55*j/29;pts.append((s*(.084+.039*r*cos(a)),-.158+.012*sin(a),1.129+.024*r*sin(a)))
  path('actual bronze mournful brow flourish '+k,pts,[.0056]*30,[.004]*30,BRONZE(),'#b78755','mask',steps=43,n=9,normal=(0,-1,0),relief=.022)
 # Actual sharp little open nose/notch on the ceramic face.
 shell_plate('dark mourning nose aperture',[(0,-.160,.938),(-.020,-.158,.898),(0,-.166,.910),(.023,-.157,.897)],(0,-1,0),'mask',material=DARK,base='#40252a',depth=.005)
 # Four separately articulated, genuinely twisted smoke ribbons envelop
 # the core without billboards; their torn tips form an original silhouette.
 ash_ribbon('long lower spiraling shroud',[(0,.01,.78),(-.178,.020,.64),(-.106,-.06,.44),(.122,-.035,.29),(.091,.07,.18),(-.04,.06,.11),(-.035,-.01,.019)],[.067,.119,.096,.085,.053,.030,.0015],[.1,.48,1.12,2.1,3.08,4.1,4.7],lambda v,t:mixbone('coil1','coil2',(t-.24)/.38) if t<.62 else mixbone('coil2','coil3',(t-.62)/.38),seed=8,hot_edge=True)
 ash_ribbon('left torn floating mantle',[(-.104,.055,1.078),(-.173,.079,.893),(-.249,.002,.762),(-.221,-.062,.624),(-.075,-.092,.505),(.098,-.018,.487),(.167,.057,.393)],[.052,.118,.139,.105,.082,.046,.0014],[.1,.5,.9,1.6,2.65,3.1,3.5],lambda v,t:mixbone('hover','mantleR',t),seed=12,hot_edge=True)
 ash_ribbon('right layered ash mantle',[(.103,.067,1.064),(.184,.101,.891),(.243,.048,.761),(.194,-.05,.647),(.041,-.10,.548),(-.106,-.10,.492)],[.065,.110,.128,.100,.066,.0015],[-.18,-.42,-.93,-1.65,-2.2,-2.8],lambda v,t:mixbone('hover','mantleL',t),seed=18,hot_edge=True)
 ash_ribbon('rear projecting split ash mantle',[(.05,.125,1.06),(.185,.188,.914),(.227,.156,.793),(.161,.145,.661),(.013,.175,.575)],[.042,.084,.083,.058,.0015],[.3,.85,1.45,2.0,2.9],'mantleL',seed=26)
 # Two pointed horns of cindered cloth rise above the crown, rather than
 # actual horns shared with the Imp. The ribbon is the whole design.
 ash_ribbon('left flowing crest scarf',[(.095,.065,1.094),(.164,.105,1.231),(.116,.117,1.323),(.031,.088,1.369),(-.029,.05,1.41)],[.046,.075,.067,.036,.0018],[.1,.56,1.15,1.89,2.2],'crestL',seed=16)
 ash_ribbon('right curling crest scarf',[(-.093,.064,1.109),(-.182,.113,1.252),(-.205,.086,1.337),(-.132,.045,1.362),(-.06,.01,1.333)],[.042,.067,.052,.031,.0018],[-.2,-.6,-1.1,-1.75,-2.35],'crestR',seed=22)
 # Actual controlled tongues of ember fill the winding gaps in the shroud.
 flame('lower twisting exposed ember',[(.012,-.02,.668),(-.065,-.034,.566),(-.029,-.035,.474),(.075,-.023,.388),(.088,.004,.307)],[.035,.071,.058,.041,.002],'coil1')
 flame('thin lower ember trail',[(.092,.023,.327),(.065,.013,.248),(-.026,.026,.173),(-.068,.039,.086)],[.039,.035,.028,.002],'coil2')
 flame('side tiny exposed crest',[(.128,.075,1.173),(.174,.047,1.243),(.145,.012,1.313)],[.018,.026,.002],'crestL')
 def idle(i,t):
  a=2*pi*t;pose(rig,'hover',(.05*cos(a),.05*sin(a),.055*sin(a)),location=(0,0,.035*sin(a)));pose(rig,'mask',(.038*sin(a),.035*cos(a),.045*sin(a-.2)))
  for j in range(1,4):pose(rig,'coil'+str(j),(.15*sin(a-j*.5),.13*cos(a-j*.5),.20*sin(a-j*.72)))
  for k,s in [('L',1),('R',-1)]:pose(rig,'mantle'+k,(.12*cos(a),s*.18*sin(a+s),s*.18*sin(a-.4)));pose(rig,'crest'+k,(.16*cos(a+s),s*.14*sin(a),.19*sin(a+s)))
 def travel(i,t):
  a=2*pi*t;pose(rig,'hover',(.20,.04*sin(a),.08*sin(a)),location=(0,0,.024*sin(a)));pose(rig,'mask',(-.13,0,.04*sin(a)));pose(rig,'coil1',(-.19,.17*sin(a),.2*sin(a)));pose(rig,'coil2',(-.28,.20*sin(a-.3),.27*sin(a-.6)));pose(rig,'coil3',(-.20,.26*sin(a-.6),.31*sin(a-1)))
  for k,s in [('L',1),('R',-1)]:pose(rig,'mantle'+k,(-.25,s*.15*cos(a),s*.13*sin(a)));pose(rig,'crest'+k,(-.13,s*.12*sin(a),s*.12*cos(a)))
 def attack(i,t):
  a=sin(pi*t);hit=sin(pi*clamp((t-.29)/.61));pose(rig,'hover',(-.17*a+.32*hit,0,.15*a),location=(0,-.07*hit,.07*a));pose(rig,'mask',(.14*a-.26*hit,0,.14*a));pose(rig,'coil1',(.36*a-.25*hit,0,.17*a));pose(rig,'coil2',(.25*a,0,.3*a));pose(rig,'coil3',(.28*a,0,.35*a))
  for k,s in [('L',1),('R',-1)]:pose(rig,'mantle'+k,(.33*a,s*.45*a,s*.51*a));pose(rig,'crest'+k,(.18*a,s*.16*a,s*.2*a))
 tracks(rig,idle,travel,attack);return rig
