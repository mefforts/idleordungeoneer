"""Tools for excavation, conservation and gem work. Y follows the handle."""
import math,sys
from math import sin,cos,pi
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'labor'))
from labor_tools import Tool,color,BRONZE,GOLD,LEATHER,IRON,OXIDE,WRAP
from salvage_motion import BEAM, BRUSH, BRUSH_TILT, FACET, CHISEL_BIAS
INK="#1f2633"
VERDIGRIS="#277c73"
WATER="#89dfc7"
BONE="#f0d79b"
DUSK="#625042"
ASH="#b56c38"
DAWN="#de9d4e"
GLOW="#ffbc65"
EDGE="#c6dedc"

def mattock():
 tool=Tool("scavenge")
 # Blackthorn haft. The rawhide stays narrow under the glove. A flared heel
 # and twin bronze bands remain visible outside the curled fingers.
 tool.shaft([(-.168,.007,INK),(-.160,.019,LEATHER),(-.146,.021,ASH),
   (-.118,.019,DAWN),(-.098,.017,LEATHER),(-.065,.015,INK),(-.052,.0144,LEATHER),
   (.054,.0145,LEATHER),(.066,.016,WRAP),(.084,.016,ASH),(.109,.0155,DAWN),
   (.157,.018,ASH),(.199,.021,DUSK),(.245,.021,INK),(.288,.024,ASH),(.326,.022,DAWN)],12)
 tool.wrap(-.057,6,.019,.0153)
 for y,r in [(-.144,.023),(-.069,.018),(.062,.018),(.175,.021)]:
  tool.shaft([(y-.008,r-.003,INK),(y-.005,r,BRONZE),(y+.001,r+.001,GOLD),
     (y+.006,r,BRONZE),(y+.008,r-.003,INK)],10,1)
 tool.shaft([(.179,.018,INK),(.192,.024,OXIDE),(.220,.025,VERDIGRIS),(.228,.026,OXIDE),
  (.233,.028,GOLD),(.249,.027,BRONZE),(.265,.027,IRON)],10,1)
 tool.shaft([(.311,.022,INK),(.321,.026,BRONZE),(.324,.024,GOLD),(.332,.014,VERDIGRIS),(.337,.002,WATER)],10,1)
 # One forged head. A short hooked pick breaks the surface on the return,
 # opposite the wide concave adze that clears the loose earth.
 tool.iron([(-.139,.0012,.211,.214,EDGE),(-.126,.006,.217,.229,EDGE),
  (-.094,.012,.241,.264,OXIDE),(-.064,.016,.256,.298,IRON),
  (-.045,.021,.250,.306,IRON),(-.034,.030,.248,.311,BRONZE),
  (-.020,.034,.235,.316,OXIDE),(.004,.037,.229,.321,IRON),(.029,.033,.237,.316,OXIDE),
  (.043,.027,.251,.315,BRONZE),(.052,.023,.267,.313,IRON),(.072,.021,.285,.316,IRON),
  (.099,.029,.299,.323,OXIDE),(.118,.040,.304,.327,IRON),(.135,.049,.307,.326,IRON),
  (.151,.055,.304,.317,"#839ba4"),(.160,.056,.301,.311,EDGE)])
 tool.chase([(.013,.249,-.094,.0001),(.016,.274,-.064,.0025),(.021,.282,-.045,.0013),
   (.030,.283,-.034,.002),(.034,.282,-.020,.003),(.037,.275,.004,.0036),(.033,.284,.029,.003),
   (.027,.285,.043,.002),(.023,.293,.052,.0013),(.021,.300,.072,.0018),(.029,.311,.099,.0003)])
 tool.inlay(.037,.280,.002,.023,.017,tip=GLOW)
 # Crown the cutting line by 3 mm so the middle tooth is the first contact.
 blade=[]
 for t,half,depth,tone in [(0,.056,.005,"#819195"),(.52,.058,.0034,"#acbec8"),(1,.060,.00018,"#d2efeb")]:
  row=[]
  for sign in [-1,1]:
   for i in range(-6,7):
    x=-sign*i/6
    z=.159+t*(.019-.003*x*x)
    y=.306-.010*t+sign*depth
    row.append(((x*half,y,z),color(tone,1.25 if i in (-6,-5,-1,0,1,6) else .86)))
  blade.append(row)
 tool.rings(blade,1)
 tool.tip=tuple(BEAM)
 return tool

def fan():
 tool=Tool("clean")
 # Burnished oak capped in verdigris. The spiralling wound grip keys
 # the visual rotation of the worker’s fingers to the brush.
 tool.shaft([(-.124,.005,OXIDE),(-.113,.016,VERDIGRIS),(-.099,.018,INK),
  (-.073,.0115,ASH),(-.058,.0145,DUSK),(.042,.0145,ASH),
  (.061,.0154,DAWN),(.075,.018,DUSK),(.104,.010,LEATHER)],10)
 tool.shaft([(-.129,.003,BONE),(-.122,.011,WATER),(-.113,.018,VERDIGRIS),
  (-.107,.018,BRONZE),(-.103,.019,GOLD),(-.1,.017,BRONZE)],10,1)
 tool.wrap(-.061,4,.025,.015)
 # A flattened copper ferrule holds eleven separate bundles. The
 # isolated edge hairs form a soft corner when seen in profile.
 sleeve=[]
 for y,x,z,tone in [(.053,.017,.017,INK),(.060,.019,.019,GOLD),(.067,.018,.017,BRONZE),
   (.080,.021,.013,OXIDE),(.089,.025,.012,VERDIGRIS),(.099,.027,.011,INK),
   (.103,.028,.012,GOLD),(.108,.028,.012,BRONZE),(.110,.026,.011,LEATHER)]:
  row=[]
  for j in range(12):
   a=j*pi/6;row.append(((x*cos(a),y,-z*sin(a)),color(tone,.9+.23*cos(a+.4))))
  sleeve.append(row)
 tool.rings(sleeve,1)
 for i in range(-5,6):
  f=i/5
  ash=.0022*f*f+.0005*(i%3)
  rows=[]
  for t,half,r,pigment in [(0,.0036,.008,LEATHER),(.18,.004,.010,ASH),
     (.51,.0045,.012,"#ca9054"),(.81,.0044,.011,"#efc577"),(1,.004,.008,"#fff0c7")]:
   row=[]
   for j in range(6):
    a=j*pi/3
    # Cut the working ends on the real bias of the held plate so that
    # the whole fan makes contact across both directions of travel.
    z=-r*sin(a)+.002*sin(i*.81)*t
    x=(.022+.016*t)*f+half*cos(a)
    y=.104+.073*t-math.tan(BRUSH_TILT)*z*t*t-ash*t
    row.append(((x,y,z),color(pigment,(.85+.1*cos(2*i)+.12*sin(a+i*.25)))))
   rows.append(row)
  tool.rings(rows,0)
 tool.tip=tuple(BRUSH)
 return tool

def chisel():
 tool=Tool("polish")
 # Pale mineral handle and deep blue spiral. The double shoulder breaks
 # the silhouette of the grip before the bright brass ferrule.
 tool.shaft([(-.117,.005,BONE),(-.107,.019,INK),(-.084,.022,"#295181"),
   (-.072,.018,"#4f86a0"),(-.058,.014,INK),(.042,.0145,INK),
   (.066,.019,"#487691"),(.086,.0195,INK),(.104,.012,BONE)],10)
 tool.shaft([(-.121,.004,EDGE),(-.113,.015,"#83bdd9"),(-.108,.020,"#557499"),
   (-.102,.021,BRONZE),(-.099,.022,GOLD),(-.095,.021,BRONZE)],10,1)
 for i in range(5):
  y=-.056+.019*i
  tool.shaft([(y,.014,INK),(y+.002,.0156,"#ae9c85"),(y+.012,.015,"#f2dfb9"),(y+.018,.0142,"#796459")],8)
 tool.shaft([(.043,.014,INK),(.05,.019,BRONZE),(.057,.021,GOLD),(.062,.019,BRONZE),
  (.073,.017,OXIDE),(.086,.0185,IRON),(.1,.021,BRONZE),
  (.105,.021,GOLD),(.112,.014,INK),(.149,.008,IRON)],10,1)
 tool.inlay(.016,.081,0,.017,.012,tip="#91e9ff")
 # Narrow square tang widens into a pale, flat burnishing foot.
 rows=[]
 for y,x,z,k in [(.119,.009,.008,.48),(.138,.008,.007,.61),(.156,.009,.006,.57),
      (.168,.014,.006,.76),(.182,.018,.003,.91),(.193,.019,.00024,1.0)]:
  ring=[]
  for i,c in enumerate((EDGE,"#7d9cac",OXIDE,IRON,EDGE,"#fcf6d3")):
   a=i*pi/3
   span=x*cos(a)
   v=-z*sin(a)
   face=y-v/math.tan(CHISEL_BIAS) if y==.193 else y
   ring.append(((span,face,v),color(c,k)))
  rows.append(ring)
 tool.rings(rows,1,True)
 tool.tip=tuple(FACET)
 return tool

def sculpt(kind):
 return {'scavenge':mattock,'clean':fan,'polish':chisel}[kind]()
