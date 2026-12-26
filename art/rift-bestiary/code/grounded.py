"""Two original terrestrial Firmament inhabitants. Articulated low
quartz-backed crawler and lean, narrow-muzzled void hound with contact
foot geometry suitable for the independent native gait fitter."""
from rift_kit import *
from mathutils.bvhtree import BVHTree
def crawler():
 B={'root':((0,0,0),(0,0,.12),None),'body':((0,.05,.30),(0,.05,.52),'root'),'head':((0,-.27,.30),(0,-.48,.26),'body')}
 legs={};claws={}
 for s,k in [(-1,'L'),(1,'R')]:
  for j,y in enumerate((-.24,.01,.23)):
   a=(s*.17,y,.28);b=(s*(.42+.055*(j==1)),y-.10+.07*j,.31+.035*(j==0));c=(s*(.47+.045*(j==1)),y-.16+.11*j,.075);d=(c[0]+s*.035,c[1]-.045,.023)
   n=k+str(j);legs[n]=(s,a,b,c,d);B['leg'+n]=(a,b,'body');B['shin'+n]=(b,c,'leg'+n);B['tip'+n]=(c,d,'shin'+n)
  a=(s*.16,-.31,.28);b=(s*.30,-.51,.24);c=(s*.24,-.69,.22)
  claws[k]=(s,a,b,c);B['arm'+k]=(a,b,'body');B['claw'+k]=(b,c,'arm'+k);B['pincer'+k]=(c,(s*.12,-.77,.23),'claw'+k)
 rig=sk.make_rig('shard_crawler',B)
 # One continuous carapace core, faceted by a separate closed mineral
 # exoskeleton which wraps the original organic volume.
 def surf(t,a,ext=0):
  y=-.39+.90*t;s=max(.004,sin(pi*t))**.61;rx=(.31+.029*sin(t*3))*s;rz=.28*s
  z=.282+.03*sin(pi*t);return Vector(((rx+ext)*sin(a),y,z+(rz+ext)*cos(a)))
 V=[];F=[];C=[];UV=[];N=64;M=60
 for j in range(M+1):
  t=.015+.97*j/M
  for i in range(N):
   a=i*2*pi/N;v=surf(t,a,-.018)
   if cos(a)<0:v.z=.282+(v.z-.282)*.62
   V.append(v);UV.append((i/N,t));p=mix('#242a43','#53799a',max(0,cos(a))*.50);C.append(grade(p,.77+.25*sin(t*11+a*2)**2))
 for j in range(M):
  for i in range(N):
   a=j*N+i;b=j*N+(i+1)%N;F.append((a,b,b+N,a+N))
 F.extend([tuple(reversed(range(N))),tuple(M*N+i for i in range(N))])
 mesh('continuous deep carapace & underside',V,F,SKIN(),'body',C,UV)
 # Layered dorsal scutes with sharp segmented beveled margins and pointed
 # facets; exact continuous core parameterization is used for attachment.
 for s,k in [(-1,'L'),(1,'R')]:
  for j,(t0,t1) in enumerate(((.095,.28),(.27,.45),(.44,.63),(.62,.80),(.79,.91))):
   for row,(a0,a1) in enumerate(((.055,1.02),(1.0,1.55))):
    name=f'overlapping quartz exoskeletal scute {k}{j}.{row}';nx=13;ny=15;V=[];C=[];UV=[];F=[]
    for back in (False,True):
     for iy in range(ny+1):
      v=iy/ny
      for ix in range(nx+1):
       u=ix/nx;t=t0+(t1-t0)*v+.015*sin(pi*u)*(2*v-1);a=s*(a0+(a1-a0)*u+.035*sin(v*4+j))
       bev=clamp(min(u,1-u,v,1-v)*7);ridge=.062*max(0,1-abs(2*u-1)-.64*abs(2*v-1));q=surf(t,a,(-.010 if back else .008+.025*bev+ridge))
       V.append(q);UV.append((u,v));base=('#35435d','#596986','#394966','#4b5570','#344359')[j];paint=mix(base,BLUE,.39*gauss(u,.12,.18)+.15*gauss(v,.85,.14))
       C.append(grade(paint,(.57 if back else .54+.40*bev+.24*gauss(u,.38,.23)+.07*sin(v*15+u*7))))
    n=(nx+1)*(ny+1)
    for back in (False,True):
     for iy in range(ny):
      for ix in range(nx):
       a=(n if back else 0)+iy*(nx+1)+ix;q=(a,a+1,a+nx+2,a+nx+1);F.append(q[::-1] if back else q)
    boundary=list(range(nx+1))+[i*(nx+1)+nx for i in range(1,ny+1)]+[ny*(nx+1)+i for i in range(nx-1,-1,-1)]+[i*(nx+1) for i in range(ny-1,0,-1)]
    for a,b in zip(boundary,boundary[1:]+boundary[:1]):F.append((a,b,b+n,a+n))
    mesh(name,V,F,CHITIN(),'body',C,UV)
  for j in range(3):
   t=.25+.21*j;pts=[surf(t+.045*sin(i*pi/15),s*(.25+.62*i/15),.031) for i in range(16)]
   filament('incised carapace edge '+k+str(j),pts,.008,'body',BLUE,CHITIN())
 # Asymmetric, individually cut crystal clusters.
 for j,(root,tip,wx,wy,h) in enumerate([
  ((-.06,-.12,.54),(-.16,-.17,.89),.10,.072,VIO),((.04,-.10,.56),(.12,-.19,1.00),.13,.10,TEAL),
  ((.13,-.01,.52),(.31,.04,.83),.080,.051,BLUE),((-.12,.09,.52),(-.29,.17,.79),.08,.06,BLUE),
  ((-.015,.22,.50),(.04,.31,.91),.095,.073,VIO),((.09,.27,.44),(.19,.39,.68),.071,.047,TEAL),
  ((-.10,.35,.38),(-.18,.47,.58),.064,.042,BLUE)]):
  shard('individual dorsal quartz fracture '+str(j),root,tip,wx,wy,'body',h,seed=j+3)
  if j==1 or j==4:
   p=Vector(root);q=Vector(tip);filament('contained quartz seam '+str(j),[p+Vector((0,-.04,0)),p.lerp(q,.44)+Vector((0,-.064,0)),p.lerp(q,.80)+Vector((0,-.018,0))],.009,'body',TEAL,LUMEN())
 head=path('fitted continuous crawler head',[(0,-.23,.28),(0,-.36,.30),(0,-.44,.25),(0,-.49,.22)],[.105,.181,.143,.057],[.09,.133,.101,.045],SKIN(),SLATE,'head',steps=43,n=38,normal=(0,0,1),relief=.04)
 mask=fitted_mask('seated single carved crawler frontal chitin',head,[(-.145,-.42,.357),(-.09,-.46,.393),(0,-.46,.366),(.09,-.46,.393),(.145,-.42,.357),(.132,-.46,.250),(.058,-.49,.216),(0,-.49,.229),(-.058,-.49,.216),(-.132,-.46,.250)],'head',base='#4b607f',edge='#829ab3',depth=.024,mat=CHITIN())
 for s,k in [(-1,'L'),(1,'R')]:
  plate('carved anterior armored cheek '+k,[(s*.03,-.41,.401),(s*.12,-.38,.421),(s*.174,-.42,.343),(s*.149,-.475,.266),(s*.063,-.493,.234),(s*.033,-.46,.31)],(s*.35,-.6,.55),'head',base='#526988',edge=BLUE,depth=.027)
  eye('crawler '+k,(s*.089,-.488,.324),.052,.030,'head',s*.23,'#79d9c2',skin=mask,predatory=True,sclera_colors=('#9faab6','#5b6584'),iris_width=.32)
  face_curve('insect optic brow '+k,mask,[(s*.038,-.493,.354),(s*.088,-.50,.369),(s*.138,-.466,.359)],.006,'head','#304662',CHITIN())
  a,b,c=claws[k][1:];n='arm'+k;p='claw'+k
  path('flexing claw upper arm '+k,[a,Vector(a).lerp(Vector(b),.45),b],[.075,.079,.060],[.065,.068,.051],SKIN(),SLATE,n,steps=28,n=22,relief=.04)
  plate('carved blade outer claw '+k,[(s*.23,-.48,.28),(s*.36,-.52,.30),(s*.38,-.63,.244),(s*.29,-.74,.20),(s*.19,-.77,.19),(s*.245,-.66,.226),(s*.26,-.57,.26)],(s*.3,-.15,.8),p,base='#63778f',edge=BLUE,depth=.045)
  path('curved anatomical jaw claw '+k,[(s*.29,-.53,.242),(s*.34,-.62,.23),(s*.26,-.72,.20),(s*.19,-.77,.19)],[.059,.062,.045,.009],[.047,.053,.040,.005],CHITIN(),SLATE,p,steps=33,n=25,normal=(0,0,1),relief=.04)
  path('opposing articulated pincer '+k,[c,(s*.17,-.69,.224),(s*.12,-.75,.21),(s*.17,-.78,.19)],[.042,.039,.026,.003],[.031,.028,.021,.002],CHITIN(),BLUE,'pincer'+k,steps=30,n=19,relief=.05)
 for n,(s,a,b,c,d) in legs.items():
  pts=[a,Vector(a).lerp(Vector(b),.48),b,Vector(b).lerp(Vector(c),.42),c,d]
  fn=lambda v,t,n=n:mixbone('leg'+n,'shin'+n,smooth((t-.28)/.39)) if t<.80 else mixbone('shin'+n,'tip'+n,smooth((t-.80)/.19))
  path('continuous jointed mineral walker '+n,pts,[.043,.058,.038,.033,.025,.010],[.038,.049,.034,.028,.019,.007],SKIN(),SLATE,fn,steps=38,n=23,normal=(s*.35,0,1),relief=.05)
  ellipsoid('actual knee cartilage '+n,b,(.052,.050,.045),CHITIN(),BLUE,'shin'+n,n=18,m=13)
  mid=Vector(b).lerp(Vector(c),.45);end=Vector(b).lerp(Vector(c),.90)
  plate('slanted shin plate '+n,[Vector(b)+Vector((s*.03,-.023,.018)),mid+Vector((s*.036,-.028,0)),end+Vector((s*.024,-.018,-.008)),mid+Vector((-s*.014,-.036,0))],(s*.75,-.4,.2),'shin'+n,base='#516688',edge=BLUE,depth=.017)
  path('grounded mineral foot '+n,[c,Vector(c).lerp(Vector(d),.60),d],[.025,.030,.014],[.022,.017,.010],CHITIN(),SLATE,'tip'+n,steps=17,n=16,normal=(0,0,1),relief=.025)
 def idle(i,t):
  a=t*2*pi;pose(rig,'body',(.022*sin(a),0,.013*cos(a)),location=(0,0,.008*sin(a)));pose(rig,'head',(.032*sin(a-.5),0,.037*cos(a)))
  for s,k in [(-1,'L'),(1,'R')]:pose(rig,'arm'+k,(.035*sin(a+s),0,.05*s*sin(a)));pose(rig,'claw'+k,(.04*cos(a+s),0,0));pose(rig,'pincer'+k,(0,.06*sin(a),0))
 def travel(i,t):
  a=t*2*pi;pose(rig,'body',(.030*sin(a*2),0,.025*cos(a)),location=(0,0,.007*cos(a*2)));pose(rig,'head',(.038*cos(a),0,.03*sin(a)))
  for s,k in [(-1,'L'),(1,'R')]:pose(rig,'arm'+k,(.06*sin(a+s),0,.09*s*sin(a)));pose(rig,'claw'+k,(.11*cos(a+s),0,0));pose(rig,'pincer'+k,(0,.10*sin(a),0))
 def attack(i,t):
  w=sin(pi*t);hit=sin(pi*clamp((t-.26)/.68));pose(rig,'body',(-.12*w+.18*hit,0,.045*w),location=(0,-.025*hit,.035*w));pose(rig,'head',(.12*w-.13*hit,0,0))
  for s,k in [(-1,'L'),(1,'R')]:
   pose(rig,'arm'+k,(-.32*w+.40*hit,0,s*.21*w));pose(rig,'claw'+k,(.27*w-.35*hit,0,-s*.34*hit));pose(rig,'pincer'+k,(0,s*.40*w,-s*.20*hit))
 tracks(rig,idle,travel,attack);return rig
def hound():
 B={'root':((0,0,0),(0,0,.15),None),'body':((0,.09,.55),(0,-.36,.64),'root'),'neck':((0,-.36,.64),(0,-.58,.82),'body'),'head':((0,-.58,.82),(0,-.87,.77),'neck'),'jaw':((0,-.70,.73),(0,-.99,.65),'head'),'earL':((-.12,-.57,.91),(-.23,-.38,1.16),'head'),'earR':((.12,-.57,.91),(.23,-.38,1.16),'head'),'tailA':((0,.56,.56),(0,.87,.65),'body'),'tailB':((0,.87,.65),(.08,1.12,.80),'tailA'),'tailC':((.08,1.12,.80),(.15,1.34,1.02),'tailB')}
 legs={}
 for s,k in [(-1,'L'),(1,'R')]:
  for side,y in [('F',-.32),('B',.47)]:
   if side=='F':a=(s*.16,y,.63);b=(s*.228,y+.025,.31);c=(s*.212,y-.08,.075);d=(s*.220,y-.19,.025)
   else:a=(s*.15,y,.53);b=(s*.215,y-.15,.32);c=(s*.202,y+.065,.105);d=(s*.22,y-.04,.023)
   n=side+k;legs[n]=(a,b,c,d);B['leg'+n]=(a,b,'body');B['shin'+n]=(b,c,'leg'+n);B['paw'+n]=(c,d,'shin'+n)
 rig=sk.make_rig('void_hound',B)
 def skin_path(name,pts,w,h,bone,steps=48,n=36,normal=(0,0,1),base='#1f2337',light='#50647f'):
  return path(name,pts,w,h,SKIN(),base,bone,steps=steps,n=n,normal=normal,relief=.035,
   paint=lambda p,a,t,g:shaded(p,a,t,g,base,light))
 skin_path('continuous angular ribcage & tucked abdomen',[(0,-.52,.64),(0,-.35,.62),(0,-.18,.59),(0,.06,.56),(0,.31,.54),(0,.50,.52),(0,.64,.55)],
  [.089,.212,.203,.128,.143,.182,.064],[.10,.239,.193,.107,.12,.176,.071],'body',75,55)
 skin_path('continuous long neck and mane foundation',[(0,-.23,.64),(0,-.39,.71),(0,-.56,.82),(0,-.65,.83)],[.175,.177,.137,.095],[.162,.161,.136,.093],lambda v,t:mixbone('body','neck',smooth((t-.11)/.75)),58,42)
 skin_path('anatomical tapered skull & long upper muzzle',[(0,-.45,.83),(0,-.60,.854),(0,-.73,.80),(0,-.87,.747),(0,-.96,.714),(0,-1.018,.709)],[.086,.156,.126,.089,.064,.034],[.089,.15,.111,.059,.047,.034],'head',61,48,base='#252739',light='#52617f')
 skin_path('articulated lower jaw and tapered chin',[(0,-.65,.74),(0,-.75,.677),(0,-.88,.642),(0,-.99,.67)],[.103,.088,.073,.039],[.041,.041,.032,.020],'jaw',37,28,base='#243048')
 path('actual black mouth cavity',[(0,-.71,.694),(0,-.88,.672),(0,-.99,.683)],[.091,.065,.035],[.012,.012,.006],INK(),'#131729','head',steps=27,n=18,normal=(0,0,1))
 for s,k in [(-1,'L'),(1,'R')]:
  skin_path('defined scapular muscles '+k,[(s*.075,-.43,.72),(s*.17,-.32,.70),(s*.22,-.26,.55),(s*.16,-.34,.37)],[.061,.089,.083,.045],[.051,.079,.074,.042],'body',42,31,(s*.7,0,.5))
  skin_path('hind leg muscular haunch '+k,[(s*.065,.29,.55),(s*.16,.45,.60),(s*.195,.46,.43),(s*.13,.31,.31)],[.058,.101,.094,.051],[.050,.085,.076,.042],'body',42,31,(s*.7,0,.5))
  leaf('pointed sculpted outer auricle '+k,(s*.11,-.57,.919),(s*.24,-.31,1.115),.078,SKIN(),SLATE,'ear'+k,bend=(s*.027,.025,0),normal=(s*.5,-.6,.4),lobe=0,step=30,n=18,thickness=.023)
  leaf('recessed auricle cartilage '+k,(s*.124,-.581,.937),(s*.227,-.365,1.085),.049,MEMBRANE(),VIO,'ear'+k,bend=(s*.017,.015,0),normal=(s*.5,-.75,.3),lobe=0,step=26,n=14,thickness=.006)
  plate('shaped mineral brow '+k,[(s*.012,-.69,.98),(s*.089,-.59,.992),(s*.153,-.65,.913),(s*.160,-.76,.854),(s*.112,-.804,.858),(s*.043,-.75,.92)],(s*.48,-.39,.70),'head',base='#4b6080',edge=BLUE,depth=.026)
  plate('angular cheekbone facet '+k,[(s*.121,-.62,.857),(s*.166,-.71,.809),(s*.144,-.82,.755),(s*.102,-.9,.732),(s*.083,-.84,.784)],(s*.75,-.29,.25),'head',base='#546681',edge=BLUE,depth=.021)
  for j in range(2):
   y=-.82-.067*j;x=s*(.077-.014*j);path('hound seated canine tooth '+k+str(j),[(x,y,.697),(x+s*.004,y-.004,.682),(x,y-.009,.659)],[.009,.006,.0013],[.008,.005,.0011],PORCELAIN(),IVORY,'head',steps=13,n=12)
  for n,(aa,bb,cc,dd) in legs.items():
   if not n.endswith(k):continue
   front=n.startswith('F');pts=[aa,Vector(aa).lerp(Vector(bb),.44),bb,Vector(bb).lerp(Vector(cc),.48),cc,dd]
   fn=lambda v,t,n=n:mixbone('leg'+n,'shin'+n,smooth((t-.27)/.48)) if t<.81 else mixbone('shin'+n,'paw'+n,smooth((t-.81)/.18))
   skin_path('continuous articulated hound leg '+n,pts,[.092 if front else .108,.111 if front else .127,.067,.046,.037,.046],[.086,.095,.061,.043,.032,.043],fn,44,29,(s*.35,0,1))
   x,y,z=dd;ellipsoid('native grounded paw pad '+n,(x,y+.028,.052),(.065,.069,.043),SKIN(),SLATE,'paw'+n,n=24,m=16)
   for j in (-1,0,1):
    xx=x+j*.038;yy=y-abs(j)*.006
    skin_path('separate sculpted toe '+n+str(j),[(xx,yy+.031,.052),(xx,yy-.010,.04),(xx,yy-.034,.033)],[.022,.025,.013],[.023,.020,.011],'paw'+n,18,14)
    shard('small individual dark nail '+n+str(j),(xx,yy-.022,.04),(xx,yy-.056,.023),.013,.010,'paw'+n,BLUE,seed=j+3)
   mid=Vector(bb).lerp(Vector(cc),.45);end=Vector(bb).lerp(Vector(cc),.9)
   plate('subtle knee & shin armor '+n,[Vector(bb)+Vector((s*.042,-.031,.021)),mid+Vector((s*.045,-.042,0)),end+Vector((s*.025,-.022,-.005)),mid+Vector((-s*.018,-.041,.005))],(s*.55,-.70,.2),'shin'+n,base='#40546e',edge='#7390a7',depth=.021)
  # Individually sculpted swept mane locks sit over the neck and cheek.
  # Their blades follow a natural descending fur mass rather than a ring.
  for j,(y,z,w) in enumerate([(-.47,.89,.052),(-.40,.88,.067),(-.29,.83,.075),(-.48,.77,.052),(-.40,.69,.061)]):
   x=s*(.095+.022*(j%3));tip=(s*(.24+.022*(j%3)),y+.16+.035*(j%2),z-.075-.018*j)
   leaf('swept anatomical neck mane lock '+k+str(j),(x,y,z),tip,w,SKIN(),'#65758e' if j<2 else '#465872','neck',bend=(s*.028,-.012,.029),normal=(s*.7,-.32,.55),lobe=0,step=23,n=15,thickness=.013)
  # Crescent-shaped shoulder ornaments sit along the true scapula, with
  # sharper terminal quartz points and a physical ridge tracing the skin.
  plate('original crescent shoulder crest '+k,[(s*.08,-.46,.789),(s*.17,-.38,.83),(s*.23,-.25,.739),(s*.217,-.14,.65),(s*.18,-.27,.62),(s*.141,-.39,.70)],(s*.63,-.12,.67),'body',base='#4b5e7e',edge=BLUE,depth=.042)
  shard('sharp swept shoulder crystal '+k,(s*.13,-.30,.78),(s*.30,-.18,.95),.048,.039,'body',VIO if s<0 else TEAL,seed=5+s)
  filament('short star-fault beneath shoulder '+k,[(s*.192,-.15,.635),(s*.154,.015,.592),(s*.132,.14,.56),(s*.159,.26,.571)],.010,'body',TEAL,CHITIN())
 ellipsoid('carved narrow void nose',(0,-1.016,.719),(.044,.034,.030),INK(),'#151c31','head',n=27,m=16)
 # A tapered real tail spine supports independently weighted astral
 # ribbons. The silhouette reads as an alien hound rather than a wolf clone.
 pts=[(0,.52,.56),(0,.77,.58),(.01,.94,.69),(.08,1.12,.80),(.15,1.34,1.02)]
 def tailw(v,t):return mixbone('tailA','tailB',smooth(t/.64)) if t<.63 else mixbone('tailB','tailC',smooth((t-.63)/.37))
 skin_path('continuous anatomically tapered spectral tail',pts,[.067,.051,.037,.022,.003],[.065,.047,.032,.017,.002],tailw,55,28,base='#252e50',light='#566e91')
 for s,k in [(-1,'L'),(1,'R')]:
  strip('forked weighted astral tail silk '+k,[(s*.024,.75,.60),(s*.04,.90,.68),(s*.10,1.06,.79),(s*.09+.10,1.24,.90),(s*.15+.13,1.40,1.08)],[.037,.071,.066,.034,.003],tailw,base='#293651',highlight=VIO if s<0 else TEAL,twist=[.2,s*.80,s*1.2,s*.4,0])
 # Fuse only real continuous skin (not equipment, face inserts or tail silk).
 # The generic native transfer uses actual spatial surface/weight recovery.
 names=('continuous angular ribcage','continuous long neck','anatomical tapered skull','defined scapular muscles','hind leg muscular haunch','continuous articulated hound leg')
 skinparts=[ob for ob in sk.PARTS if ob.name.split(' • ',1)[-1].startswith(names)]
 if len(skinparts)>3:
  skin=unify_anatomy('unified anatomical void hound skin',skinparts,.010)
  skin.data.materials[0]=SKIN()
  tree=BVHTree.FromPolygons([v.co for v in skin.data.vertices],[tuple(p.vertices) for p in skin.data.polygons])
  for s,k in [(-1,'L'),(1,'R')]:
   eye('sharp void hound '+k,(s*.133,-.758,.825),.058,.029,'head',s*.24,'#e3a780',skin=skin,side=s*.72,predatory=True,sclera_colors=('#83929e','#3a4358'),iris_width=.44)
   outline=[(-.43,.73),(-.34,.81),(-.18,.72),(-.14,.61),(-.25,.57),(-.40,.67)]
   fitted=[]
   for y,z in outline:
    h,_,_,_=tree.ray_cast(Vector((s*1.2,y,z)),Vector((-s,0,0)),2.4)
    if h is None:h,_,_,_=tree.find_nearest(Vector((s*.18,y,z)))
    fitted.append(h)
   plate('BVH-seated anatomical shoulder chitin '+k,fitted,(s,.04,.16),'body',base='#526783',edge=BLUE,depth=.024)
 def idle(i,t):
  a=t*2*pi;pose(rig,'body',(.014*sin(a),0,.012*cos(a)),location=(0,0,.006*sin(a)));pose(rig,'neck',(.023*sin(a),0,.045*cos(a)));pose(rig,'head',(.015*cos(a),0,.030*sin(a)));pose(rig,'jaw',(.020+.016*sin(a),0,0))
  for s,k in [(-1,'L'),(1,'R')]:pose(rig,'ear'+k,(.045*sin(a+s),0,s*.065*cos(a)))
  for j,k in enumerate(('tailA','tailB','tailC')):pose(rig,k,(.075*sin(a-j*.7),0,.13*cos(a-j*.6)))
 def travel(i,t):
  a=t*2*pi;pose(rig,'body',(.025*sin(2*a),0,.025*cos(a)),location=(0,0,.009*sin(2*a)));pose(rig,'neck',(.045*cos(a),0,.047*sin(a)));pose(rig,'head',(-.029,0,.038*cos(a)));pose(rig,'jaw',(.055+.04*sin(a),0,0))
  for s,k in [(-1,'L'),(1,'R')]:pose(rig,'ear'+k,(.10*sin(a+s),0,s*.07*cos(a)))
  for j,k in enumerate(('tailA','tailB','tailC')):pose(rig,k,(.12*sin(a-j*.7),0,.20*cos(a-j*.6)))
 def attack(i,t):
  w=sin(pi*t);hit=sin(pi*clamp((t-.28)/.66));pose(rig,'body',(-.10*w+.19*hit,0,0),location=(0,-.046*hit,.03*w));pose(rig,'neck',(-.27*w+.29*hit,0,0));pose(rig,'head',(.14*w-.20*hit,0,0));pose(rig,'jaw',(.54*w-.24*hit,0,0))
  for s,k in [(-1,'L'),(1,'R')]:pose(rig,'ear'+k,(-.25*w,0,s*.12*w))
  for j,k in enumerate(('tailA','tailB','tailC')):pose(rig,k,(.22*w,0,.31*w*(j+1)/3))
 tracks(rig,idle,travel,attack);return rig
