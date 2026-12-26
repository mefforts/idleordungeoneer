"""Star moth: original celestial lepidopteran with four independently
articulated sculpted pinions, swept armor antennae, and branching thin veins."""
from rift_kit import *
def moth():
 B={'root':((0,0,0),(0,0,.15),None),'body':((0,.12,.52),(0,-.16,.84),'root'),'head':((0,-.16,.83),(0,-.32,.98),'body'),'abdomen':((0,.07,.61),(0,.35,.33),'body'),'tail':((0,.35,.33),(0,.49,.14),'abdomen')}
 outlines={}
 for s,k in [(-1,'L'),(1,'R')]:
  rootF=(s*.13,.015,.79);rootB=(s*.12,.115,.59)
  B['wingF'+k]=(rootF,(s*.73,.16,1.03),'body');B['wingB'+k]=(rootB,(s*.57,.37,.36),'body')
  B['antenna'+k]=((s*.09,-.22,.98),(s*.21,-.17,1.29),'head')
  for j in range(2):
   p=(s*.10,-.12+.12*j,.60-.09*j);q=(s*.25,-.20+.15*j,.38-.07*j)
   B['leg'+k+str(j)]=(p,q,'body')
  outlines['wingF'+k]=(rootF,[(s*.23,-.015,.90),(s*.40,.012,1.11),(s*.68,.08,1.31),(s*.98,.16,1.34),(s*.85,.25,1.12),(s*.80,.30,.96),(s*.67,.35,.84),(s*.53,.34,.78),(s*.43,.31,.80),(s*.31,.24,.73),(s*.18,.11,.76)])
  outlines['wingB'+k]=(rootB,[(s*.21,.15,.70),(s*.42,.28,.73),(s*.62,.36,.68),(s*.79,.43,.52),(s*.69,.49,.41),(s*.53,.50,.30),(s*.44,.45,.19),(s*.38,.39,.35),(s*.28,.31,.38),(s*.20,.20,.48)])
 rig=sk.make_rig('star_moth',B)
 # Continuous tapered thorax surface, plus a smoothly weighted tapered
 # abdomen. No separate sphere body silhouette.
 path('continuous moth thorax',[(0,.16,.60),(0,.07,.68),(0,-.06,.77),(0,-.15,.86),(0,-.22,.91)],[.11,.176,.171,.132,.070],[.106,.164,.155,.120,.064],SKIN(),NIGHT,'body',steps=59,n=42,normal=(0,0,1),relief=.041,
  paint=lambda p,a,t,g:shaded(p,a,t,g,'#343550','#6b7799'))
 path('shaped long abdominal volume',[(0,.09,.62),(0,.20,.52),(0,.29,.39),(0,.37,.28),(0,.45,.18),(0,.49,.14)],[.12,.137,.099,.066,.035,.004],[.10,.111,.086,.056,.024,.003],SKIN(),SLATE,lambda v,t:mixbone('abdomen','tail',smooth((t-.48)/.50)),steps=58,n=31,normal=(0,0,1),relief=.038,
  paint=lambda p,a,t,g:grade(mix('#262c4a','#6c668e',.33+.34*cos(t*17)**2+.10*sin(a*3)),.68+.30*(1-g)))
 skin=path('continuous forebody head',[(0,-.12,.85),(0,-.23,.91),(0,-.30,.96),(0,-.36,.92)],[.085,.142,.137,.057],[.079,.139,.12,.065],SKIN(),SLATE,'head',steps=43,n=34,normal=(0,0,1),relief=.036)
 face=[(-.132,-.333,.992),(-.06,-.36,1.029),(0,-.37,1.036),(.06,-.36,1.029),(.132,-.333,.992),(.113,-.361,.882),(0,-.394,.85),(-.113,-.361,.882)]
 mask=fitted_mask('dark partial chitin moth orbital carapace',skin,[(-.132,-.333,.992),(-.061,-.36,1.030),(0,-.37,1.016),(.060,-.36,1.030),(.132,-.333,.992),(.113,-.361,.909),(0,-.394,.895),(-.113,-.361,.909)],'head',base='#4d455f',edge='#7f6981',depth=.009,mat=CHITIN())
 for s,k in [(-1,'L'),(1,'R')]:
  eye('moth optic '+k,(s*.067,-.388,.956),.058,.043,'head',-s*.16,'#e7c394',skin=mask,sclera_colors=('#665a75','#302b4e'),iris_width=.76)
  for j in range(4):
   # Distinct swept scales form the collar ruff, each with a natural
   # gradual taper; no repeated detached spheres around the neck.
   x=s*(.06+.038*j);z=.87-.035*j
   leaf('swept moonmoth neck scale '+k+str(j),(x,-.17,z),(s*(.20+.023*j),-.12+.018*j,z-.10-.019*j),.038-j*.002,MEMBRANE(),'#a28b9b' if j%2==0 else '#756987','body',bend=(s*.018,-.015,.012),normal=(s*.3,-.8,.5),lobe=0,step=20,n=12,thickness=.009)
  a=(s*.085,-.25,1.004);b=(s*.15,-.23,1.14);c=(s*.22,-.17,1.24);d=(s*.26,-.12,1.36)
  path('curved antenna cartilage '+k,[a,b,c,d],[.020,.016,.011,.002],[.017,.014,.010,.002],CHITIN(),BLUE,'antenna'+k,steps=37,n=16,relief=.04)
  shard('star antenna tip '+k,(s*.238,-.147,1.30),(s*.271,-.112,1.397),.023,.017,'antenna'+k,VIO if s<0 else TEAL,seed=3+s)
  # Moonstone ridges on tiny claws, and interlocking abdominal chitin.
  for j in range(2):
   p=(s*.10,-.12+.12*j,.60-.09*j);q=(s*.25,-.20+.15*j,.38-.07*j);e=(s*.28,-.26+.12*j,.40-.06*j)
   path('bent ventral insect leg '+k+str(j),[p,(s*.20,p[1]-.035,p[2]-.10),q,e],[.026,.024,.017,.004],[.023,.020,.014,.003],CHITIN(),BLUE,'leg'+k+str(j),steps=26,n=16,relief=.03)
  for j in range(3):
   x=s*(.104-.013*j);y=.16+.075*j;z=.57-.092*j
   plate('abdominal overlapping brushed-chitin petal '+k+str(j),[(x,y-.05,z+.06),(x+s*.029,y+.04,z+.02),(x*.75,y+.095,z-.04),(x*.45,y+.045,z-.06),(x*.50,y-.026,z+.014)],(s*.8,-.04,.4),'abdomen',base='#516180',edge=VIO,depth=.013)
  rootF,ptsF=outlines['wingF'+k];rootB,ptsB=outlines['wingB'+k]
  for bi,(root,pts,bone) in enumerate(((rootF,ptsF,'wingF'+k),(rootB,ptsB,'wingB'+k))):
   # Actual closed membranes, irregular naturally cut margins and
   # localized color. Distinct upper/lower patterns form a species mark.
   wing('original celestial '+('fore' if bi==0 else 'hind')+'wing '+k,root,pts,(0,-1,.37),bone,base='#283351' if bi==0 else '#353452',accent=VIO if bi==0 else '#6379a0',pattern=bi*.55)
   r=Vector(root);no=Vector((0,-1,.37)).normalized()
   # Venation follows the actual fold equation from the membrane helper.
   for j in ([1,3,5,7,9] if not bi else [1,3,5,7]):
    p=Vector(pts[j]);curve=[]
    for i in range(13):
     t=.06+.90*i/12;fold=.052*sin(pi*t)*(.65+.35*cos(j*.9+bi*.55));curve.append(r.lerp(p,t)+no*(fold+.005))
    filament('true reinforced membrane vein '+bone+str(j),curve,.007 if bi==0 else .006,bone,BLUE if j%3 else VIO,CHITIN())
   # Small actual raised opal mark at each outer wing shoulder, not an
   # emissive wing surface. A distinct broken constellation silhouette.
   j=3 if bi==0 else 4;p=Vector(pts[j]);t=.72;fold=.052*sin(pi*t)*(.65+.35*cos(j*.9+bi*.55));center=r.lerp(p,t)+no*(fold+.008)
   d=Vector((s*.02,0,.02));filament('small opal wing constellation '+bone,[center-d,center+Vector((0,-.002,.023)),center+d,center+Vector((s*.025,-.002,-.018)),center+Vector((0,0,-.027))],.005,bone,TEAL,CHITIN())
  # Long antenna-like trailing filaments from the lower pinion edges.
  strip('weighted tail of hind membrane '+k,[ptsB[6],(s*.46,.49,.16),(s*.42,.50,.063),(s*.34,.51,.02)],[.029,.024,.012,.002],'wingB'+k,base='#40466a',highlight=VIO,twist=[0,s*.60,s*.20,s*.95])
 face_curve('moth parted mouth',mask,[(-.032,-.402,.881),(0,-.409,.872),(.032,-.402,.881)],.0055,'head','#24304a',INK())
 def motion(t,amp,speed,drive=0):
  a=t*2*pi*speed
  for s,k in [(-1,'L'),(1,'R')]:
   pose(rig,'wingF'+k,(.075*sin(a),s*amp*sin(a+.15),s*.11*cos(a)))
   pose(rig,'wingB'+k,(-.063*sin(a-.3),s*amp*.84*sin(a-.35),s*.13*cos(a-.30)))
   pose(rig,'antenna'+k,(.085*sin(a+s*.2),0,s*.035*cos(a)))
   for j in range(2):pose(rig,'leg'+k+str(j),(.11*sin(a+j*.6),0,s*.07*cos(a+j*.7)))
 def idle(i,t):
  a=t*2*pi;motion(t,.32,2);pose(rig,'body',(.036*sin(a),0,.050*cos(a)),location=(0,0,.041*sin(a)));pose(rig,'head',(.024*cos(a),0,.030*sin(a)));pose(rig,'abdomen',(.079*cos(a-.2),0,.05*sin(a)));pose(rig,'tail',(.10*cos(a-.6),0,.14*sin(a-.6)))
 def travel(i,t):
  a=t*2*pi;motion(t,.63,3);pose(rig,'body',(.14+.06*sin(a),0,.073*cos(a)),location=(0,0,.06*sin(a)));pose(rig,'head',(-.065,0,.039*sin(a)));pose(rig,'abdomen',(.14*sin(a),0,.12*cos(a)));pose(rig,'tail',(.20*sin(a-.5),0,.15*cos(a-.5)))
 def attack(i,t):
  w=sin(pi*t);hit=sin(pi*clamp((t-.27)/.67));motion(t,.66*w,2);pose(rig,'body',(-.19*w+.30*hit,0,.10*w),location=(0,-.05*hit,.09*w));pose(rig,'head',(.14*w-.19*hit,0,0));pose(rig,'abdomen',(-.26*w+.30*hit,0,.19*w));pose(rig,'tail',(.32*w,0,.21*hit))
 tracks(rig,idle,travel,attack);return rig
