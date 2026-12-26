"""A skeletal, six-legged crypt predator; distinctly not a scaled insect."""
from crypt_creature_kit import *
def build_crawler():
 bones={'root':((0,0,0),(0,0,.12),None),'body':((0,.17,.40),(0,-.30,.51),'root'),'neck':((0,-.28,.51),(0,-.47,.68),'body'),'head':((0,-.47,.68),(0,-.73,.57),'neck'),'jaw':((0,-.61,.49),(0,-.86,.44),'head'),'tail1':((0,.28,.40),(0,.53,.37),'body'),'tail2':((0,.53,.37),(.07,.76,.45),'tail1'),'tail3':((.07,.76,.45),(.16,.96,.58),'tail2')}
 legs={}
 for s,k in [(-1,'L'),(1,'R')]:
  for j,(a,b,c,d,e) in enumerate([
   ((.14,-.26,.49),(.36,-.37,.70),(.53,-.54,.34),(.62,-.66,.085),(.68,-.78,.025)),
   ((.15,.005,.46),(.42,.04,.65),(.62,.13,.31),(.74,.19,.073),(.80,.20,.018)),
   ((.12,.27,.41),(.32,.43,.58),(.52,.59,.25),(.58,.78,.07),(.63,.81,.016))]):
   a,b,c,d,e=[(s*p[0],p[1],p[2]) for p in (a,b,c,d,e)];q=k+str(j)
   bones['leg'+q]=(a,b,'body');bones['shin'+q]=(b,c,'leg'+q);bones['ankle'+q]=(c,d,'shin'+q);bones['claw'+q]=(d,e,'ankle'+q);legs[q]=(a,b,c,d,e)
 rig=sk.make_rig('grave_crawler',bones)
 # Living joints remain dark; every pale contour over this narrow tendon
 # trunk belongs to a skeletal structure and leaves actual cavities.
 path('Continuous axial dry sinew',[(0,-.40,.52),(0,-.24,.50),(0,-.04,.48),(0,.18,.41),(0,.38,.37)],[.06,.107,.090,.077,.03],[.06,.090,.078,.062,.027],CHITIN(),'#39313d','body',steps=55,n=31,normal=(0,0,1),relief=.24)
 for i in range(12):
  y=-.37+i*.065;z=.53-.14*(i/11);r=.057-.014*(i/11)
  ellipsoid('Dorsal vertebral centrum '+str(i),(0,y,z),(r,.037,.034),BONE(),IVORY,'body',n=21,m=12)
  path('Tall asymmetric pointed spinous process '+str(i),[(0,y,z+.024),(.014*sin(i),y+.012,z+.087),(.025*sin(i),y+.061,z+.105-.025*i/11)],[r*.65,r*.33,.002],[.026,.019,.0015],BONE(),'#b8a78e','body',steps=15,n=11,normal=(0,1,0),relief=.12)
  if i<9:
   sgn=1 if i%2 else -1;width=.14+.057*sin(pi*(i+.5)/9);bottom=.285-.025*i/9
   for s in [-1,1]:
    pts=[(s*.025,y,z-.008),(s*width*.65,y+.003,z-.015),(s*width,y+.037,z-.09),(s*width*.74,y+.052,bottom),(s*.044,y+.063,bottom-.016)]
    path('Open rib cage '+str(i)+str(s),pts,[.022,.022,.020,.016,.005],[.017,.020,.017,.013,.004],BONE(),IVORY,'body',steps=25,n=12,normal=(0,1,0),relief=.12)
 path('Underside keel and sternum',[(0,-.31,.295),(0,-.12,.27),(0,.08,.258),(0,.24,.259)],[.037,.041,.033,.015],[.022,.028,.024,.013],BONE(),'#baa68d','body',steps=32,n=15)
 for s,k in [(-1,'L'),(1,'R')]:
  leaf('Scythe-like scapular ridge '+k,(s*.071,-.30,.57),(s*.178,-.16,.385),.062,BONE(),IVORY,'body',bend=(s*.061,-.01,.035),normal=(s*.7,0,.8),step=24,n=15,thickness=.022)
  leaf('Back plate '+k,(s*.045,.19,.447),(s*.132,.38,.342),.057,BONE(),'#ae9e88','body',bend=(s*.037,.015,.026),normal=(s*.6,0,.8),step=22,n=14,thickness=.019)
  for j in range(3):
   key=k+str(j);a,b,c,d,e=map(Vector,legs[key]);r=.041-.003*j
   knuckle('Ball and socket hip joint '+key,a,r*1.22,'leg'+key)
   bone_segment('Sweeping femur '+key,a,b,r,'leg'+key,bow=s*.023)
   knuckle('Sharp knee articulation '+key,b,r*1.13,'shin'+key)
   av,bv=b,c
   bone_segment('Long curved tibial bone '+key,av,bv,r*.87,'shin'+key,bow=s*.036)
   bone_segment('Lateral independent splint bone '+key,av+Vector((s*.032,.012,-.014)),bv+Vector((s*.019,.012,.014)),r*.41,'shin'+key,bow=s*.032,steps=15,N=10)
   knuckle('Articulation of hooked lower limb '+key,c,r*.76,'ankle'+key)
   bone_segment('Needle slender distal bone '+key,c,d,r*.65,'ankle'+key,bow=s*.015)
   leaf('Angled knee spur '+key,b+Vector((-s*.013,.016,.012)),b+Vector((s*.081,.090,.099)),r*.70,BONE(),'#c2b198','shin'+key,bend=(s*.014,-.012,.016),normal=(0,1,1),step=15,n=11,thickness=.013)
   path('Curved primary claw '+key,[d,d.lerp(e,.46)+Vector((s*.013,-.012,.03)),e],[r*.82,r*.55,.002],[r*.67,r*.42,.002],BONE(),LIGHT_BONE,'claw'+key,steps=17,n=13,normal=(0,0,1),relief=.065)
   end=e+Vector((-s*.04,.045,-.004))
   path('Hooked opposing claw '+key,[d,d.lerp(end,.5)+Vector((0,0,.027)),end],[r*.56,r*.39,.0015],[r*.44,r*.30,.0015],BONE(),'#b6a189','claw'+key,steps=12,n=10)
   tendon('Dry knee binding '+key,b.lerp(a,.13),b.lerp(c,.21),r*.43,'shin'+key)
 # Swept, segmented long neck; cranial sculpture is a custom arthropod
 # skull with waxy cheekbone ridges, separate mandibles and recessed eyes.
 path('Cervical tendon column',[(0,-.25,.49),(0,-.37,.57),(0,-.48,.66),(0,-.55,.65)],[.082,.092,.086,.08],[.075,.077,.066,.07],CHITIN(),'#51414e',lambda q,t:mixbone('body','neck',(t-.10)/.60),steps=40,n=28,normal=(0,0,1),relief=.23)
 for i in range(5):
  t=i/4;y=-.30-t*.20;z=.53+t*.12
  path('Exposed cervical collar '+str(i),[(-.063,y,z),(-.041,y+.005,z+.068),(0,y,z+.087),(.041,y+.005,z+.068),(.063,y,z)],[.014,.020,.024,.020,.014],[.011,.014,.016,.014,.011],BONE(),'#c1b099','neck',steps=18,n=12)
 path('Animal skull elongated frontal and nasal bone',[(0,-.46,.67),(0,-.56,.67),(0,-.66,.635),(0,-.77,.576),(0,-.86,.548)],[.10,.151,.131,.081,.029],[.11,.127,.105,.062,.030],BONE(),'#c2b29e','head',steps=49,n=46,normal=(0,0,1),relief=.12)
 path('Actual lower mandible body',[(0,-.54,.56),(0,-.64,.49),(0,-.76,.455),(0,-.857,.475)],[.083,.103,.063,.028],[.039,.048,.033,.019],BONE(),'#af9e8c','jaw',steps=36,n=28,normal=(0,0,1),relief=.10)
 for s,k in [(-1,'L'),(1,'R')]:
  q=ellipsoid('Deep orbital shadow cavity '+k,(s*.112,-.662,.650),(.052,.040,.043),VOID(),'#21172b','head',n=29,m=19);q['detail_face']=True
  q=ellipsoid('Violet glowing recessed orb '+k,(s*.127,-.683,.655),(.025,.021,.024),GLOW(),'#b6a1e8','head',n=26,m=17);q['detail_face']=True
  leaf('Angular skull orbital flange '+k,(s*.055,-.624,.742),(s*.162,-.682,.665),.053,BONE(),LIGHT_BONE,'head',bend=(s*.035,-.026,.003),normal=(s*.6,-.5,.7),step=24,n=15,thickness=.020)
  path('Open-looking cheek arch '+k,[(s*.105,-.55,.61),(s*.173,-.620,.587),(s*.129,-.721,.54),(s*.075,-.78,.527)],[.029,.034,.023,.012],[.024,.029,.019,.009],BONE(),IVORY,'head',steps=27,n=14)
  for j in range(4):
   q=(s*(.095-j*.015),-.66-.048*j,.548-.006*j)
   path('Upper recurved fang '+k+str(j),[q,(q[0]+s*.007,q[1]-.012,q[2]-.049),(q[0]-s*.009,q[1]-.011,q[2]-.072+(j*.006))],[.022,.014,.0018],[.018,.012,.0015],BONE(),LIGHT_BONE,'head',steps=15,n=11,relief=.04)
   q=(s*(.091-j*.015),-.65-.047*j,.483-.003*j)
   path('Lower recurved fang '+k+str(j),[q,(q[0]+s*.007,q[1]-.01,q[2]+.039),(q[0]-s*.009,q[1]-.012,q[2]+.056)],[.015,.010,.0016],[.012,.008,.0012],BONE(),IVORY,'jaw',steps=13,n=10)
  for j in range(2):
   a=(s*(.065+.025*j),-.49+.055*j,.741);b=(s*(.20+.04*j),-.30+.058*j,.86-.015*j)
   path('Backward swept skull crest '+k+str(j),[a,Vector(a).lerp(Vector(b),.44)+Vector((s*.05,-.01,.032)),b],[.046,.030,.004],[.029,.023,.002],BONE(),'#baaa97','head',steps=25,n=15,normal=(0,0,1),relief=.14)
 # Long tapering tail with graduated bony volumes and serpentine articulation.
 pts=[Vector((0,.28,.40)),Vector((0,.53,.37)),Vector((.07,.76,.45)),Vector((.16,.96,.58))]
 path('Tail dorsal sinew',pts,[.048,.041,.028,.005],[.040,.035,.022,.004],CHITIN(),'#514653',lambda q,t:mixbone('tail1','tail2',t*2) if t<.5 else mixbone('tail2','tail3',(t-.5)*2),steps=38,n=16,normal=(0,0,1),relief=.20)
 for j in range(12):
  t=j/12;p=cat(pts,t);r=.046*(1-.61*t);group='tail1' if t<.35 else 'tail2' if t<.68 else 'tail3'
  ellipsoid('Segmented caudal vertebra '+str(j),p,(r,r*.85,r*.77),BONE(),IVORY,group,n=18,m=11)
  leaf('Caudal pointed crest '+str(j),p+Vector((0,0,r*.4)),p+Vector((.01,.07,r*1.55)),r*.55,BONE(),'#b5a48b',group,bend=(0,0,.015),normal=(0,0,1),step=12,n=9,thickness=.007)
 # Fragments of burial wraps caught around its front shoulder and tail.
 drape('Torn side shoulder textile',[(-.12,-.23,.54,.075,.017,.4),(-.165,-.15,.40,.071,.026,.9),(-.17,-.02,.23,.046,.018,1.0),(-.17,.073,.14,.032,.013,1.2)],['body','body','body'],'#564965',8,16,25)
 ring_trim('Old restraint neck ring',(0,-.365,.605),.091,'neck',base='#92775c',axis=(0,-.85,.46),thick=.014)
 def idle(i,t):
  a=t*2*pi;pose(rig,'body',(.035*cos(a),0,.02*sin(a)),(0,0,.013*cos(a)));pose(rig,'neck',(.075*sin(a),.07*cos(a),.08*sin(a)));pose(rig,'head',(.05*cos(a),.05*sin(a),0));pose(rig,'jaw',(.13+.08*sin(a),0,0))
  for j in range(1,4):pose(rig,'tail'+str(j),(.065*sin(a-j*.3),.10*cos(a-j*.5),.13*sin(a-j*.6)))
 def travel(i,t):
  idle(i,t);a=t*2*pi;pose(rig,'body',(.055*cos(a*2),0,.045*sin(a)),(0,0,.024*abs(sin(a))));pose(rig,'neck',(.06*cos(a),0,.05*sin(a)))
  for s,k in [(-1,'L'),(1,'R')]:
   for j in range(3):
    v=sin(a+(pi if (j%2==0)==(s>0) else 0));q=k+str(j)
    pose(rig,'leg'+q,(.36*v,.045*s*v,s*.20*v));pose(rig,'shin'+q,(-.48*max(0,v),0,s*.08*cos(a)));pose(rig,'ankle'+q,(.42*max(0,v),0,0));pose(rig,'claw'+q,(-.18*max(0,v),0,0))
 def attack(i,t):
  idle(i,t);wind=sin(pi*clamp(t/.46));hit=sin(pi*clamp((t-.26)/.62));pose(rig,'body',(-.18*wind+.27*hit,0,0),(0,-.025*hit,.055*wind));pose(rig,'neck',(.25*wind-.34*hit,0,0));pose(rig,'head',(-.11*wind+.16*hit,0,0));pose(rig,'jaw',(.63*wind+.22*hit,0,0))
  for s,k in [(-1,'L'),(1,'R')]:
   q=k+'0';pose(rig,'leg'+q,(-.44*wind+.45*hit,0,s*.32*wind));pose(rig,'shin'+q,(-.23*wind,0,0));pose(rig,'claw'+q,(.36*hit,0,0))
 tracks(rig,idle,travel,attack);return rig
