"""Emberling — tiny coal spirit with a ceremonial ceramic mask and actual
sculpted eyes, broken armor, a twisting plume and articulated feet."""
from ember_kit import *
def build_emberling():
 rig=sk.make_rig('emberling',{'root':((0,0,0),(0,0,.10),None),'body':((0,0,.24),(0,0,.65),'root'),'mask':((0,-.10,.37),(0,-.14,.76),'body'),'footL':((.12,0,.14),(.13,-.070,.035),'root'),'footR':((-.12,0,.14),(-.13,-.070,.035),'root'),'flame1':((0,.14,.62),(0,.23,.94),'body'),'flame2':((0,.23,.94),(.08,.15,1.20),'flame1')})
 # Coal core is a single asymmetrical taper, with a pointed lowest node
 # and large rounded forehead to give the creature a designed expression.
 def skull(x,y,z,a,t):
  return x+sin(t*5)*.014,y+.015*cos(a*3)*sin(pi*t),z+.014*sin(a*2+.5)*sin(pi*t)
 core=loft('sculpted pear-shaped coal heart',[(.115,0,-.015,.055,.055),(.18,-.008,-.005,.156,.130),(.30,-.008,-.003,.229,.181),(.46,.0,.010,.265,.209),(.60,.008,.023,.237,.197),(.70,.014,.041,.175,.141),(.78,.018,.058,.045,.063)],COAL(),'#60414c','body',n=60,m=48,sculpt=skull,relief=.07,paint=lambda v,a,t,g:grade(mix('#402e37','#916052',.19+.36*t+.12*sin(a*3+t*6)),.89+.33*(1-g)))
 # Angular but rounded tiles fit precisely onto the front coal core,
 # divided by actual fissures. Their irregular silhouettes are not a grid.
 front_tile('coal forehead shard A',core,[(-.090,.665),(-.027,.690),(-.015,.597),(-.042,.550),(-.102,.583)],'mask','#70525b',.017)
 front_tile('coal forehead shard B',core,[(.016,.677),(.106,.637),(.130,.565),(.043,.571),(.024,.603)],'mask','#78585e',.021)
 front_tile('coal bridge upper',core,[(-.032,.538),(.018,.553),(.043,.506),(.008,.453),(-.024,.465)],'mask','#644953',.018)
 front_tile('lower coal shard L',core,[(.016,.433),(.067,.410),(.133,.373),(.107,.319),(.035,.288),(.013,.336)],'mask','#71535c',.022)
 front_tile('lower coal shard R',core,[(-.023,.435),(-.061,.391),(-.119,.378),(-.168,.327),(-.094,.295),(-.032,.323)],'mask','#5c4553',.018)
 front_tile('chin coal shard L',core,[(.030,.257),(.106,.285),(.111,.253),(.063,.196),(.015,.171)],'mask','#795860',.021)
 front_tile('chin coal shard R',core,[(-.028,.263),(-.088,.279),(-.126,.239),(-.074,.192),(-.018,.168)],'mask','#69515a',.019)
 # Hot inner wounds are deliberately traced over the surface and partition
 # its visible charcoal face into angular fractured mineral shapes.
 hot_vein('coal face central fracture',[(0,-.155,.674),(-.021,-.199,.581),(.011,-.214,.505),(-.015,-.207,.390),(.018,-.174,.248),(-.005,-.117,.163)],.014,'mask','#ff761f')
 hot_vein('branching cheek furnace L',[(.009,-.210,.48),(.077,-.203,.428),(.150,-.160,.372),(.183,-.126,.300)],.009,'mask','#ff7c25')
 hot_vein('branching cheek furnace R',[(-.014,-.204,.37),(-.086,-.196,.333),(-.151,-.146,.29)],.012,'mask','#e76526')
 # Ceramic frame surfaces overlap the mass around its edge, leaving a
 # genuine opening across the face. A tall crest is the Emberling signature.
 for s in (-1,1):
  # An enormous bright amber eye, surrounded by a dark recess and chiseled
  # moving brow, not a texture decal.
  center=Vector((s*.106,-.207,.469));start=len(sk.PARTS)
  optic('large spirit optic '+str(s),0,0,0,.068,.061,'mask',slant=-s*.017)
  rr=Matrix.Rotation(s*.30,3,'Z')
  for ob in sk.PARTS[start:]:
   for v in ob.data.vertices:v.co=center+rr@v.co
   ob.data.update()
  shell_plate('forged ivory upper orbit '+str(s),[(s*.022,-.183,.618),(s*.081,-.183,.656),(s*.175,-.136,.658),(s*.224,-.136,.558),(s*.184,-.183,.496),(s*.164,-.223,.522),(s*.121,-.233,.553),(s*.070,-.222,.567)],(s*.36,-.88,.27),'mask',material=BONE,base='#d4a87b',depth=.042,trim=False,crest=(s*.137,-.222,.614))
  shell_plate('ivory curved lower cheek guard '+str(s),[(s*.226,-.104,.443),(s*.240,-.115,.345),(s*.190,-.166,.232),(s*.061,-.183,.152),(s*.027,-.148,.182),(s*.109,-.205,.266),(s*.177,-.198,.341)],(s*.45,-.78,-.20),'mask',material=BONE,base='#bc916b',depth=.045,trim=True,crest=(s*.176,-.218,.287))
  shell_plate('ivory side flange '+str(s),[(s*.207,-.097,.656),(s*.244,-.012,.711),(s*.271,-.071,.577),(s*.277,-.082,.443),(s*.225,-.131,.363),(s*.200,-.147,.465)],(s*.79,-.46,.19),'mask',material=BONE,base='#bf987c',depth=.039)
  # Distinct nested horns and curling antique cast line.
  path('ceramic crescent side horn '+str(s),[(s*.217,-.029,.568),(s*.272,-.012,.661),(s*.248,.015,.772),(s*.178,.026,.808)],[.052,.047,.032,.0018],[.034,.030,.020,.0014],BONE(),'#cba180','mask',steps=32,n=24,normal=(s*.56,-.76,.1),relief=.02)
  spiral=[(s*(.180+(.048-.030*k/23)*cos((k/23)*1.55*pi)), -.167-.025*sin(pi*k/23),.611+(.031-.018*k/23)*sin((k/23)*1.55*pi)) for k in range(24)]
  path('incised bronze brow spiral '+str(s),spiral,[.005]*24,[.003]*24,BRONZE(),'#92603a','mask',steps=46,n=9,normal=(0,-1,0),relief=.02)
  # A pair of broken side tiles over the charcoal backing.
  shell_plate('fractured side coal facet '+str(s),[(s*.175,.081,.622),(s*.225,.066,.536),(s*.258,-.008,.432),(s*.224,.049,.377),(s*.177,.143,.464)],(s*.66,.7,.13),'body',base='#795560',depth=.021)
  # Individually articulated stubby feet and two carved toes.
  x=s*.129;bone='footL' if s>0 else 'footR'
  path('compact articulated ember ankle '+str(s),[(x,.024,.193),(s*.151,.007,.087),(s*.144,-.039,.056)],[.065,.085,.069],[.063,.062,.050],COAL(),'#69505b',bone,steps=26,n=25,normal=(0,0,1),relief=.04,paint=palette)
  for j in (-1,1):
   shell_plate('carved ember toe '+str(s)+'.'+str(j),[(x+j*.029-.024,-.055,.083),(x+j*.029+.026,-.055,.083),(x+j*.029+.031,-.114,.006),(x+j*.029-.026,-.119,.006)],(0,-.66,.74),bone,base='#74545a',depth=.021)
 # The high asymmetric ivory crest is thick like a broken kiln finial.
 crest=path('ivory curved central finial',[(0,-.163,.594),(.014,-.129,.726),(.087,-.033,.852),(.138,.026,.985),(.114,.084,1.074),(.025,.11,1.104)],[.080,.099,.067,.043,.025,.002],[.043,.045,.037,.028,.014,.001],BONE(),'#d1a886','mask',steps=68,n=36,normal=(0,-1,.1),relief=.045,paint=lambda v,a,t,g:grade(mix('#b88869','#e4be95',.30+.45*sin(pi*t)),.88+.27*(1-g)))
 carve_channels(crest,[([(-.035,-.19,.69),(.01,-.179,.738),(.075,-.108,.819)],(0,-1,0),.009,.004,False),([(.09,-.042,.89),(.119,.003,.932),(.124,.006,.987)],(0,-1,0),.007,.003,False)])
 # The actual bronze crescent chase is an inlaid visual motif following
 # the front sculpt, paired with the separate ceramic finial.
 path('antique crest inlaid sweep',[(-.043,-.189,.675),(.02,-.174,.708),(.062,-.133,.778),(.082,-.096,.827)],[.009,.010,.009,.003],[.004,.005,.004,.002],BRONZE(),'#ad794d','mask',steps=30,n=13,normal=(0,-1,0),relief=.02)
 hot_vein('finial kiln fracture',[(.022,-.175,.659),(.035,-.142,.753),(.081,-.079,.831)],.008,'mask','#df5922')
 # Flames coil and branch behind the hard shell. Irregular taper and
 # separate tongues create the silhouette without a billboard.
 flame('long curving ember plume',[(0,.127,.581),(-.076,.193,.745),(-.168,.204,.911),(-.125,.158,1.045),(.032,.099,1.151),(.123,.045,1.256)],[.090,.140,.122,.090,.044,.002], 'flame1')
 flame('secondary curved plume fork',[(-.081,.179,.70),(-.215,.151,.79),(-.283,.084,.93),(-.228,.018,1.06),(-.153,-.005,1.11)],[.055,.079,.065,.038,.002],'flame1')
 flame('thin upper flame tongue',[(.002,.126,.988),(.073,.13,1.112),(.177,.066,1.176),(.235,.035,1.172)],[.043,.060,.034,.002],'flame2')
 # Tiny carved mouth shaped as an expressive furnace slit.
 path('little molten mouth',[(-.049,-.196,.309),(-.020,-.213,.296),(.025,-.209,.300),(.047,-.195,.312)],[.006,.009,.008,.004],[.003,.005,.004,.002],GLOW(),'#f3711c','mask',steps=20,n=13,normal=(0,-1,0),relief=.02)
 def idle(i,t):
  a=2*pi*t;pose(rig,'body',(.028*cos(a),.045*sin(a),.035*sin(a)),location=(0,0,.012*sin(a)),scale=(1-.022*sin(a),1-.022*sin(a),1+.034*sin(a)));pose(rig,'mask',(.025*cos(a+.2),.035*sin(a),.025*sin(a+.4)));pose(rig,'flame1',(.1*sin(a),.18*sin(a+.5),.09*cos(a)));pose(rig,'flame2',(.14*sin(a-.7),.18*cos(a),.18*cos(a-.8)))
 def travel(i,t):
  a=2*pi*t;pose(rig,'body',(.10,.06*sin(a),.08*sin(a)),location=(0,0,.035*abs(sin(a))),scale=(1-.025*abs(sin(a)),1,1+.04*abs(sin(a))));pose(rig,'mask',(-.06,.025*sin(a),0))
  for n,s in [('footL',1),('footR',-1)]:pose(rig,n,(.39*sin(a+(pi if s<0 else 0)),0,.03*s),location=(0,0,.008*max(0,s*sin(a))))
  pose(rig,'flame1',(-.18,.20*sin(a),.13*sin(a)));pose(rig,'flame2',(-.14,.21*cos(a),.18*sin(a-.3)))
 def attack(i,t):
  a=sin(pi*t);p=sin(pi*clamp((t-.30)/.60));pose(rig,'body',(-.10*a+.26*p,0,0),location=(0,-.03*p,.055*a),scale=(1+.06*a,1+.06*a,1-.07*a));pose(rig,'mask',(.10*a-.15*p,0,0));pose(rig,'flame1',(.32*a-.22*p,.17*a,.25*a));pose(rig,'flame2',(.34*a,.19*a,.25*a));pose(rig,'footL',(.1*a,0,0));pose(rig,'footR',(.1*a,0,0))
 tracks(rig,idle,travel,attack);return rig
