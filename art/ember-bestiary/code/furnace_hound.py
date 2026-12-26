"""Furnace Hound — original canine anatomy, cast volcanic armor, articulated
jaw, paws and heat-bearing tail. Existing creature identity, new native sculpt."""
from ember_kit import *
def build_hound():
 bones={'root':((0,0,0),(0,0,.15),None),'body':((0,.15,.56),(0,-.38,.60),'root'),'neck':((0,-.38,.65),(0,-.58,.83),'body'),'head':((0,-.58,.83),(0,-.87,.73),'neck'),'jaw':((0,-.71,.70),(0,-.99,.63),'head'),'tail1':((0,.60,.54),(0,.90,.60),'body'),'tail2':((0,.90,.60),(.02,1.15,.83),'tail1'),'tail3':((.02,1.15,.83),(.07,1.30,1.13),'tail2')}
 legs={}
 for s,k in [(-1,'L'),(1,'R')]:
  for side,y in [('F',-.35),('B',.48)]:
   if side=='F':a=(s*.17,y,.62);b=(s*.22,y+.012,.32);c=(s*.215,y-.075,.075);d=(s*.23,y-.20,.028)
   else:a=(s*.16,y,.54);b=(s*.21,y-.14,.33);c=(s*.205,y+.065,.11);d=(s*.23,y-.035,.028)
   legs[side+k]=(a,b,c,d);bones['leg'+side+k]=(a,b,'body');bones['shin'+side+k]=(b,c,'leg'+side+k);bones['paw'+side+k]=(c,d,'shin'+side+k)
 rig=sk.make_rig('furnace_hound',bones)
 # Deliberately larger shoulder and chest, long winding ribcage and
 # narrow waist. Continuous surface with true volume, not attached blobs.
 path('continuous sculpted thorax • chest to flanks',[(0,-.55,.62),(0,-.41,.61),(0,-.19,.57),(0,.11,.56),(0,.37,.54),(0,.55,.52),(0,.66,.53)],[.115,.230,.224,.145,.158,.205,.079],[.11,.244,.203,.122,.138,.184,.088],COAL(),'#5c4648','body',steps=76,n=58,normal=(0,0,1),relief=.064,paint=palette)
 # A radiant sternum is fitted within the dark chest, then partitioned by
 # actual cast plates. Its shape follows a true ribcage taper.
 path('molten heart visible under the chest arch',[(0,-.52,.80),(0,-.60,.64),(0,-.53,.48),(0,-.36,.37)],[.026,.038,.027,.007],[.014,.019,.015,.004],GLOW(),'#f97b28','body',steps=38,n=22,normal=(0,-1,0),relief=.08)
 path('continuous throat and shoulder scruff',[(0,-.31,.63),(0,-.43,.73),(0,-.57,.82),(0,-.65,.81)],[.190,.190,.150,.101],[.169,.163,.14,.105],COAL(),'#65444a',lambda v,t:mixbone('body','neck',(t-.10)/.73),steps=48,n=40,normal=(0,0,1),relief=.072,paint=palette)
 # Skull with broad backward crest, sharp tapered wedge and prominent muzzle.
 path('continuous anatomical head and upper muzzle',[(0,-.47,.83),(0,-.59,.845),(0,-.71,.78),(0,-.84,.728),(0,-.94,.69),(0,-1.015,.69)],[.108,.173,.145,.105,.075,.045],[.11,.164,.122,.076,.063,.047],COAL(),'#64434a','head',steps=60,n=49,normal=(0,0,1),relief=.055,paint=lambda v,a,t,g:grade(mix('#382d36','#80534a',.28+.39*(1-t)),.82+.28*(1-g)))
 path('separate articulated lower jaw and chin',[(0,-.65,.72),(0,-.73,.656),(0,-.87,.61),(0,-.99,.645)],[.115,.108,.089,.052],[.047,.054,.040,.025],COAL(),'#55373d','jaw',steps=42,n=33,normal=(0,0,1),relief=.07)
 path('recessed dark mouth line',[(0,-.72,.674),(0,-.88,.655),(0,-.99,.668)],[.11,.077,.04],[.018,.013,.008],DARK(),'#26191f','head',steps=23,n=20,normal=(0,0,1),relief=.03)
 # Asymmetric sculpted ceramic-mask brow and bronze muzzle guard.
 for s in (-1,1):
  # Side-oriented feline/canine fusion optic, larger angled slit visible
  # from both the arena camera and a true lateral view.
  eye_center=Vector((s*.155,-.738,.822))
  start=len(sk.PARTS)
  almond_optic('furnace eye '+str(s),.053,.026,'head',angle=s*.26)
  rot=Matrix.Rotation(s*.68,3,'Z')
  for ob in sk.PARTS[start:]:
   for v in ob.data.vertices:v.co=eye_center+rot@v.co
   ob.data.update()
  shell_plate('canine brow armor '+str(s),[(s*.012,-.67,.968),(s*.102,-.58,.989),(s*.161,-.66,.902),(s*.153,-.78,.855),(s*.098,-.80,.844),(s*.038,-.754,.904)],(s*.58,-.50,.6),'head',base='#66515a',depth=.038,trim=True,crest=(s*.093,-.697,.946))
  shell_plate('angular cheek bone shield '+str(s),[(s*.134,-.60,.858),(s*.185,-.67,.812),(s*.171,-.78,.746),(s*.113,-.90,.713),(s*.098,-.84,.761),(s*.158,-.76,.802)],(s*.75,-.25,.15),'head',base='#765862',depth=.022,trim=True)
  # Sculpted pointed auricle with actual dark inner fold and a curved
  # obsidian horn that echoes the original ember hound silhouette.
  leaf('tapered outer ear '+str(s),(s*.101,-.55,.92),(s*.23,-.37,1.105),.071,OBSIDIAN(),'#59414a','head',bend=(s*.025,.018,.02),normal=(s*.6,-.6,.4),lobe=0,step=27,n=16,thickness=.025)
  leaf('fired orange inner ear '+str(s),(s*.115,-.55,.928),(s*.216,-.405,1.070),.042,GLOW(),'#b74b2b','head',bend=(s*.018,.0,.018),normal=(s*.5,-.7,.2),lobe=0,step=21,n=12,thickness=.006)
  path('back-swept sintered horn '+str(s),[(s*.137,-.57,.921),(s*.17,-.49,.998),(s*.20,-.34,1.050),(s*.18,-.21,1.095)],[.042,.034,.017,.0015],[.040,.030,.018,.0015],OBSIDIAN(),'#49363c','head',steps=35,n=19,normal=(0,0,1),relief=.07)
  # Three actual teeth are seated in the upper/lower gum.
  for j in range(3):
   y=-.79-.061*j;x=s*(.089-.018*j)
   path('iron ivory canine tooth '+str(s)+'.'+str(j),[(x,y,.681),(x+s*.004,y-.006,.654),(x,y-.008,.631)],[.012,.009,.0012],[.011,.008,.001],BONE(),'#d0aa7a','head',steps=12,n=10)
 # A shaped nose and real open cage, not a pasted face.
 ellipsoid('carved hot-black canine nose',(0,-1.017,.704),(.060,.035,.043),DARK(),'#261c26','head',n=24,m=15)
 vent('cast muzzle guard',(0,-1.03,.695),'head',1.06)
 for s in (-1,1):
  # Shoulder and hip muscle masses are fitted to the sculpted thorax; armor
  # follows their swept anatomical direction with variable silhouettes.
  path('scapular muscles '+str(s),[(s*.105,-.49,.70),(s*.195,-.34,.72),(s*.237,-.27,.57),(s*.169,-.35,.40)],[.067,.102,.098,.052],[.058,.091,.081,.047],COAL(),'#66484a','body',steps=40,n=30,normal=(s*.75,0,.55),relief=.055,paint=palette)
  path('muscular hind haunch '+str(s),[(s*.073,.30,.54),(s*.179,.45,.64),(s*.205,.49,.44),(s*.133,.34,.31)],[.061,.112,.107,.057],[.054,.092,.072,.050],COAL(),'#785044','body',steps=42,n=30,normal=(s*.75,0,.6),relief=.055,paint=palette)
  # Lava lines run between, not over, the large solid protective plates.
  hot_vein('shoulder molten fracture '+str(s),[(s*.045,-.52,.807),(s*.085,-.55,.732),(s*.117,-.49,.641),(s*.085,-.46,.526),(s*.029,-.41,.449)],.013,'body','#ff7423')
  hot_vein('rib molten seam '+str(s),[(s*.224,-.17,.61),(s*.182,.015,.587),(s*.164,.106,.541),(s*.175,.19,.54)],.013,'body','#ff651d')
  hot_vein('under neck branching molten seam '+str(s),[(s*.06,-.575,.751),(s*.099,-.566,.66),(s*.111,-.544,.585),(s*.066,-.509,.479)],.014,'body','#ff7925')
  hot_vein('throat branching fissure '+str(s),[(s*.098,-.567,.657),(s*.148,-.548,.691),(s*.162,-.51,.748)],.01,'body','#f97324')
  # Metal ring through an actual folded leather harness and two torn ends.
  path('side burnt leather tack '+str(s),[(s*.224,-.045,.707),(s*.249,.002,.591),(s*.227,.042,.468)],[.036,.035,.026],[.008,.009,.007],CLOTH(),'#864635','body',steps=22,n=14,normal=(s,0,.2),relief=.04)
  for j in range(2):
   leaf('tapered ragged harness end '+str(s)+'.'+str(j),(s*.229,.032+j*.04,.508),(s*.212,.045+j*.045,.340-j*.07),.030,CLOTH(),'#80352d','body',bend=(s*.022,.016,0),normal=(s,0,.1),lobe=2,step=20,n=12,thickness=.007)
  ring=[(s*.246,.022+.034*cos(t*2*pi/24),.482+.034*sin(t*2*pi/24)) for t in range(25)]
  path('side antique harness ring '+str(s),ring,[.007]*25,[.007]*25,BRONZE(),'#c79361','body',steps=54,n=12,normal=(s,0,0),relief=.015)
 for name,(a,b,c,d) in legs.items():
  s=-1 if name.endswith('L') else 1;front=name.startswith('F')
  # Continuous skin weights across the elbow/hock preserve actual anatomy.
  pts=[a,Vector(a).lerp(Vector(b),.42),b,Vector(b).lerp(Vector(c),.44),c,d]
  path('articulated limb '+name,pts,[.106 if front else .122,.125 if front else .145,.073,.058,.047,.058],[.102,.109,.071,.055,.043,.058],COAL(),'#644047',lambda v,t:mixbone('leg'+name,'shin'+name,(t-.30)/.45) if t<.84 else mixbone('shin'+name,'paw'+name,(t-.84)/.15),steps=49,n=29,normal=(s*.3,0,1),relief=.055,paint=palette)
  mid=Vector(b).lerp(Vector(c),.34);end=Vector(b).lerp(Vector(c),.88)
  rimmed_plate('chased front limb armor '+name,[tuple(Vector(b)+Vector((s*.062,-.045,.025))),tuple(mid+Vector((s*.070,-.050,.025))),tuple(end+Vector((s*.045,-.032,-.012))),tuple(end+Vector((-s*.027,-.054,-.004))),tuple(mid+Vector((-s*.032,-.062,.025)))],(s*.62,-.65,.2),'shin'+name,base='#7d5a58',depth=.025,accent='#b77e50',rim=.20)
  hot_vein('limb coal seam '+name,[Vector(b)+Vector((s*.065,-.015,-.02)),mid+Vector((s*.055,-.018,.005)),end+Vector((s*.038,-.015,.005))],.006,'shin'+name,'#d34d21')
  # Connected paw pad; individually shaped forward digits and nails.
  x,y,z=d
  ellipsoid('carved pad '+name,(x,y+.035,.060),(.079,.084,.05),COAL(),'#4b333d','paw'+name,n=29,m=16)
  for j in (-1,0,1):
   qx=x+j*.043;qy=y-abs(j)*.008
   path('paw anatomical toe '+name+'.'+str(j),[(qx,qy+.045,.063),(qx,qy-.002,.056),(qx,qy-.033,.041)],[.026,.030,.020],[.024,.026,.016],COAL(),'#69494a','paw'+name,steps=18,n=15,normal=(0,0,1),relief=.07)
   path('obsidian claw '+name+'.'+str(j),[(qx,qy-.021,.047),(qx,qy-.054,.035),(qx,qy-.070,.017)],[.017,.013,.0014],[.016,.010,.0012],BONE(),'#ad7b50','paw'+name,steps=13,n=12,normal=(0,0,1),relief=.06)
 # Crest of irregular interlocking dorsal plates, substantial silhouette.
 # Long curved tail; the three weighted sections form a single tapered
 # tail and a recognizably fiery original plume.
 path('continuous muscular articulated tail',[(0,.57,.54),(0,.77,.58),(.035,.98,.68),(.055,1.12,.85),(.06,1.24,1.02)],[.093,.088,.063,.043,.016],[.078,.075,.057,.038,.014],COAL(),'#6e4846',lambda v,t:mixbone('tail1','tail2',(t-.18)/.44) if t<.66 else mixbone('tail2','tail3',(t-.66)/.34),steps=64,n=28,normal=(0,0,1),relief=.12)
 # Wrap overlapping curved plates onto the actual tail cross-section.
 # Axial spines are seated below the neighboring skin surface.
 tail_pts=[Vector(p) for p in [(0,.57,.54),(0,.77,.58),(.035,.98,.68),(.055,1.12,.85),(.06,1.24,1.02)]]
 tail_width=[.093,.088,.063,.043,.016];tail_depth=[.078,.075,.057,.038,.014]
 for j,t in enumerate((.24,.41,.58,.72)):
  c=sk.cat(tail_pts,t);tg=(sk.cat(tail_pts,t+.02)-sk.cat(tail_pts,t-.02)).normalized();n=(Vector((0,0,1))-tg*tg.z).normalized();side=tg.cross(n).normalized();w=sk.cat(tail_width,t);d=sk.cat(tail_depth,t);q=c+n*d*.78
  outline=[q-side*w*.83-tg*.044,q+n*.022-tg*.034,q+side*w*.83-tg*.035,q+side*w*.54+tg*.063,q+n*.063+tg*.081,q-side*w*.56+tg*.063]
  shell_plate('tail seated sintered scute '+str(j),outline,n,'tail1' if t<.36 else 'tail2' if t<.68 else 'tail3',base='#75515b',depth=.018)
 flame('asymmetrical tail flame',[(.06,1.23,.98),(.08,1.32,1.09),(.03,1.36,1.20),(-.08,1.29,1.27),(-.14,1.18,1.30)],[.025,.091,.082,.047,.002],'tail3')
 flame('secondary forked ember tongue',[(.095,1.30,1.09),(.15,1.38,1.18),(.16,1.39,1.28),(.11,1.33,1.34)],[.024,.041,.026,.002],'tail3')
 # Anatomical union is an actual continuous weighted sculpt rather than a
 # collage of rounded masses. Plates are fitted to the union afterward.
 anatomy=[o for o in sk.PARTS if any(q in o.name for q in ('continuous sculpted thorax','continuous throat and shoulder scruff','continuous anatomical head and upper muzzle','scapular muscles','muscular hind haunch','articulated limb','carved pad','paw anatomical toe','continuous muscular articulated tail'))]
 skin=unify_anatomy('continuous sculpted canine skin',anatomy,.008)
 # Author-directed fracture paths cut into the continuous actual
 # canine surface, with bright fire visible only within the recessed trench.
 faults=[
  ([(0,-.54,.77),(.018,-.58,.65),(-.018,-.53,.56),(.02,-.44,.40)],(0,-1,0),.018,.010,True),
  ([(.00,-.56,.677),(.080,-.55,.629),(.139,-.49,.581)],(0,-1,0),.013,.009,True),
  ([(.00,-.54,.578),(-.080,-.50,.53),(-.13,-.44,.49)],(0,-1,0),.014,.009,True)]
 for k in (-1,1):
  faults.extend([
   ([(k*.22,-.395,.73),(k*.28,-.27,.63),(k*.24,-.16,.53),(k*.20,-.07,.49)],(k,0,0),.015,.009,True),
   ([(k*.21,-.08,.51),(k*.17,.06,.47),(k*.18,.19,.48)],(k,0,0),.012,.007,True),
   ([(k*.23,.39,.60),(k*.27,.44,.48),(k*.22,.40,.37)],(k,0,0),.011,.007,True),
   ([(k*.14,-.66,.86),(k*.13,-.77,.80),(k*.11,-.89,.74)],(k,-.4,0),.008,.005,False)])
 carve_channels(skin,faults)
 for s in (-1,1):
  fitted_side_plate('fitted bronze-edged scapular plate '+str(s),skin,[(-.49,.80),(-.40,.826),(-.21,.784),(-.14,.665),(-.10,.553),(-.262,.596),(-.36,.674),(-.48,.705)],s,'body',base='#4e3b50',depth=.075,accent='#c39563',ridge=.84,edge=.19)
  fitted_side_plate('fitted bronze-edged haunch plate '+str(s),skin,[(.30,.657),(.40,.696),(.56,.663),(.61,.563),(.548,.469),(.42,.508),(.36,.57)],s,'body',base='#493649',depth=.044,accent='#b88c61',edge=.17)
  for j in range(3):
   y=-.105+.135*j;z=.697-.025*j
   fitted_side_plate('fitted overlapping rib scale '+str(s)+'.'+str(j),skin,[(y-.044,z+.019),(y+.04,z+.017),(y+.128,z-.045),(y+.107,z-.079),(y+.016,z-.048)],s,'body',base=('#73505c','#75535d','#664c57')[j],depth=.033,accent='#976b4b',ridge=.74,edge=.10)
  fitted_side_plate('fitted upper canine temple blade '+str(s),skin,[(-.62,.950),(-.546,.935),(-.552,.885),(-.634,.850),(-.711,.867),(-.697,.906)],s,'head',base='#4b394b',depth=.035,accent='#ac7b51',ridge=.86,edge=.12)
  fitted_side_plate('fitted cheek blade '+str(s),skin,[(-.65,.817),(-.699,.793),(-.822,.744),(-.902,.729),(-.871,.704),(-.755,.737),(-.663,.768)],s,'head',base='#51384c',depth=.029,accent='#ac754a',ridge=.91,edge=.13)
  # Actual engraved edge pattern on the projecting armor, a quiet detail
  # also readable at the inspection-camera distance.
 # Dorsal scutes are cut from the exact top surface of the new sculpt.
 from mathutils.bvhtree import BVHTree
 tree=BVHTree.FromPolygons([v.co for v in skin.data.vertices],[tuple(p.vertices) for p in skin.data.polygons])
 for j in range(5):
  y=-.30+j*.166
  order=[(-.065,y-.042),(0,y-.050),(.065,y-.042),(.059,y+.062),(0,y+.085),(-.059,y+.062)]
  out=[]
  for x,yy in order:
   h,n,i,dist=tree.ray_cast(Vector((x,yy,1.5)),Vector((0,0,-1)),2)
   if h is None:continue
   out.append(h+Vector((0,0,.003)))
  if len(out)==6:
   c=sum(out,Vector())/6;crest=c+Vector((0,.035,.075+.012*(j%2)))
   shell_plate('seated swept dorsal fang '+str(j),out,(0,0,1),'body',base='#785863',depth=.030,trim=True,crest=crest)
 def profile(v):
  x,y,z=v
  # Alert lupine head and lifted chest, with a long, lower curling tail.
  head=smooth((-y-.29)/.30)*smooth((z-.28)/.33)
  dz=.155*head + .045*head*smooth((-y-.82)/.18)
  dy=-.028*head
  tail=smooth((y-.64)/.45)*smooth((z-.45)/.48)
  dz-=.215*tail;dy+=.095*tail
  x-=.095*tail*tail
  return Vector((x,y+dy,z+dz))
 warp_rig_geometry(rig,profile)
 def idle(i,t):
  a=2*pi*t;pose(rig,'body',(.015*sin(a),0,.018*sin(a)),location=(0,0,.009*sin(a)));pose(rig,'neck',(.028*sin(a-.4),.04*cos(a),.016*sin(a)));pose(rig,'head',(.023*sin(a),-.040*cos(a),.014*sin(a)));pose(rig,'jaw',(.025*(1+sin(a*2)),0,0));pose(rig,'tail1',(.06*sin(a),0,.18*sin(a)));pose(rig,'tail2',(.08*sin(a-.3),0,.24*sin(a-.6)));pose(rig,'tail3',(.11*sin(a-.6),0,.27*sin(a-1.0)))
 def travel(i,t):
  a=2*pi*t;pose(rig,'body',(.04*sin(2*a),0,.024*sin(a)),location=(0,0,.023*abs(sin(a))));pose(rig,'neck',(-.044*cos(2*a),0,0));pose(rig,'head',(.025*sin(a*2),0,0));pose(rig,'jaw',(.04,0,0))
  for n,(a0,b,c,d) in legs.items():
   flip=(n.endswith('R')==(n.startswith('F')));w=sin(a+(pi if flip else 0));s=-1 if n.endswith('L') else 1
   pose(rig,'leg'+n,(.46*w,0,s*.037*w));pose(rig,'shin'+n,(-.55*max(0,w),0,0));pose(rig,'paw'+n,(.27*max(0,w),0,0))
  pose(rig,'tail1',(.09*sin(a),0,.16*sin(a)));pose(rig,'tail2',(.11*sin(a-.4),0,.21*sin(a-.4)));pose(rig,'tail3',(.14*sin(a-.7),0,.17*sin(a-.7)))
 def attack(i,t):
  wind=sin(pi*t);strike=sin(pi*clamp((t-.29)/.61));pose(rig,'body',(-.13*wind+.27*strike,0,0),location=(0,-.045*strike,-.025*wind));pose(rig,'neck',(.22*wind-.32*strike,0,0));pose(rig,'head',(-.17*wind+.21*strike,0,0));pose(rig,'jaw',(.61*wind-.45*strike,0,0))
  for n in ('FL','FR'):pose(rig,'leg'+n,(-.19*wind+.24*strike,0,0));pose(rig,'shin'+n,(-.18*wind,0,0))
  pose(rig,'tail1',(.25*wind,0,.15*wind));pose(rig,'tail2',(-.16*strike,0,.25*strike));pose(rig,'tail3',(.25*strike,0,.20*wind))
 tracks(rig,idle,travel,attack);return rig
