"""Oathbound armory refinement: original recurve bow with actual flexing
limbs/working string, forged continuous blade profiles and equipment hardware.
Run on the v12.4 editable Oathbound master, not on a runtime mesh."""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from core import *
rest()
W='weapons';G=Vector((.436,-.05,.913));R=Vector((-.436,-.05,.913))
# The entire recurve is held in the actual left-hand weapon socket.
# The limbs and string have independent deform controls.
specs=[]
for q,s in [(1,'upper'),(-1,'lower')]:
 p=G+Vector((0,.015,q*.185));t=G+Vector((0,.148,q*.605))
 specs.append(('bow.limb.'+s,p,t,'weapon.L',(0,-1,0)))
 specs.append(('bow.tip.'+s,t,t+Vector((0,0,q*.05)),'bow.limb.'+s,(0,-1,0)))
nock=G+Vector((0,.148,.045))
specs.append(('bow.nock',nock,nock+Vector((0,0,.09)),'weapon.L',(0,-1,0)))
specs.append(('bow.arrow',nock,nock+Vector((0,-.62,0)),'weapon.L',(0,0,1)))
add_bones(specs)
def newmat(name,c,r,m=0):
 return mat(name,c,r,m)
laminate=newmat('Bow • aged walnut laminated heartwood',(.115,.060,.035),.62)
# Paint original wood with a directionally layered UV pigment, rather than a
# flat brown material. Real raised laminate strips are separate geometry.
def pigment(u,t):
 r=.67+.17*sin(u*2*pi*9+.8*sin(t*13))+.10*sin(u*2*pi*21+.5*cos(t*29))+.10*gauss(t,.17,.11)
 return (.16*r,.080*r,.036*r,1)
leather=bpy.data.materials['Darkleather'];steel=bpy.data.materials['Blackiron'];edge=bpy.data.materials['Silver'];brass=bpy.data.materials['Brass'];bone=newmat('Bow • weathered horn lamination',(.23,.18,.112),.52);stringmat=newmat('Bow • waxed flax string',(.36,.29,.18),.73)
def BW(q,t):
 lab='upper' if q>0 else 'lower';w=smooth((t-.19)/.23);tip=smooth((t-.90)/.095)
 return {'weapon.L':1-w,'bow.limb.'+lab:w*(1-tip),'bow.tip.'+lab:w*tip}
def arm_path(q):
 # Actual asymmetric recurves, top and lower limbs with sculpted taper,
 # irregular lamination, horn tips and steel inlays.
 return [G+Vector((0,y,q*z)) for z,y in [(0,0),(.095,-.009),(.185,-.024),(.31,-.019),(.425,.018),(.515,.092),(.57,.164),(.605,.148)]]
def curved(label,points,widths,depths,q,mat_,shift=(0,0,0),section=None,n=28,M=72):
 v=[];f=[];uv=[];co=[];weights=[]
 for i in range(M+1):
  t=i/M;p=hermite(points,t)+Vector(shift(t) if callable(shift) else shift);ta=(hermite(points,min(1,t+.002))-hermite(points,max(0,t-.002))).normalized();a=Vector((1,0,0));b=ta.cross(a).normalized()
  w=max(.0008,hermite(widths,t));d=max(.0007,hermite(depths,t))
  for j in range(n):
   an=2*pi*j/n;cx=cos(an);cy=sin(an);# flattened, rounded diamond-limb cross section
   x=math.copysign(abs(cx)**.78,cx);y=math.copysign(abs(cy)**.78,cy)
   v.append(tuple(p+a*w*x+b*d*y));uv.append((j/n,t));co.append(pigment(j/n,t));weights.append(BW(q,t))
 for i in range(M):
  for j in range(n):
   a=i*n+j;b=i*n+(j+1)%n;f.append((a,b,b+n,a+n))
 f += [tuple(reversed(range(n))),tuple(M*n+j for j in range(n))]
 color=co if mat_ is laminate else None
 o=mesh(label,v,f,mat_,W,'bow',weights,uv,color,closed=True)
 if color:
  if not laminate.node_tree.nodes.get('Bow pigment'):
   cn=laminate.node_tree.nodes.new('ShaderNodeVertexColor');cn.name='Bow pigment';cn.layer_name='Pigment';laminate.node_tree.links.new(cn.outputs['Color'],laminate.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
 return o
for q,s in [(1,'upper'),(-1,'lower')]:
 pts=arm_path(q)
 curved('Recurve '+s+' • sculpted laminated limb',pts,[.027,.033,.036,.032,.025,.017,.011,.007],[.019,.017,.015,.012,.011,.010,.007,.004],q,laminate)
 # Broad inset contrasting horn layer on the belly (continuous and weighted).
 curved('Recurve '+s+' • horn belly lamination',pts,[.021,.026,.030,.027,.020,.014,.010,.005],[.005,.006,.007,.006,.005,.004,.003,.002],q,bone,shift=lambda t:(0,hermite([.015,.014,.013,.011,.010,.009,.006,.002],t),0),n=20,M=62)
 for side in [-1,1]:
  curved('Recurve '+s+' • steel edge binding '+str(side),pts,[.0055,.006,.0044,.004,.0035,.003,.002,.0017],[.0065,.006,.005,.004,.0035,.003,.002,.0015],q,edge,shift=lambda t,side=side:(side*hermite([.023,.030,.033,.029,.022,.015,.009,.004],t),0,0),n=16,M=55)
 # Swept metal reinforcement following the bow's geometry, not a floating cap.
 for j,t in enumerate([.11,.25,.73,.88,.955]):
  p=hermite(pts,t);ta=(hermite(pts,min(1,t+.001))-hermite(pts,max(0,t-.001))).normalized();ss=.022 if t<.55 else .011+.005*(1-t)
  c=pathmesh('Recurve '+s+' • chased reinforcement collar '+str(j),[p-ta*.012,p,p+ta*.012],[ss,ss*1.13,ss],[ss*.65,ss*.74,ss*.65],brass,W,'bow',lambda v,q=q,t=t:BW(q,t),steps=12,n=20)
  # core helper expects a weight string or list, not a single mapping.
 # Pointed leaf-shaped forged grip shoulder plate at each limb root.
 for side in [-1,1]:
  p=G+Vector((side*.020,-.022,q*.075));p2=G+Vector((side*.030,-.014,q*.152))
  pathmesh('Recurve '+s+' • intricate arched shoulder trace '+str(side),[p,p.lerp(p2,.40)+Vector((side*.011,-.004,0)),p2],[.0075,.011,.0015],[.003,.004,.001],edge,W,'bow','weapon.L',steps=32,n=16)
# The fitted grip has a rounded palm swell, actual winding, brass ends and
# small rivets rather than a uniform cylinder.
pts=[G+Vector((0,.002,z)) for z in [-.078,-.045,0,.045,.078]]
pathmesh('Recurve • palm-fitted leather grip',pts,[.022,.026,.029,.025,.022],[.019,.024,.025,.023,.019],leather,W,'bow','weapon.L',steps=55,n=36)
for j in range(10):
 z=-.067+j*.014;pts=[]
 for k in range(33):
  a=k/32*2*pi;pts.append(G+Vector((.027*cos(a),.023*sin(a),z+.009*k/32)))
 pathmesh('Recurve • bound leather winding '+str(j),pts,[.004]*33,[.003]*33,leather,W,'bow','weapon.L',steps=42,n=12,normal=(0,0,1))
for q in [-1,1]:
 p=G+Vector((0,0,.087*q));pathmesh('Recurve • chased grip end '+str(q),[p+Vector((0,0,-.01)),p,p+Vector((0,0,.01))],[.023,.031,.024],[.020,.028,.021],brass,W,'bow','weapon.L',steps=22,n=36)
 for side in [-1,1]:
  ellipsoid('Recurve • hammered brass pin',p+Vector((side*.027,-.006,0)),(.0045,.007,.007),edge,W,'bow','weapon.L',seg=18,rows=10)
# Waxed string is a real two-segment skin. Each thin cylindrical segment
# interpolates between the tip and actual nock bone.
for q,s in [(1,'upper'),(-1,'lower')]:
 end=G+Vector((0,.148,q*.605));a=nock;b=end;d=(b-a).normalized();x=Vector((1,0,0));y=d.cross(x).normalized();verts=[];fs=[];uv=[];weights=[];N=12;M=32
 for i in range(M+1):
  t=i/M;v=a.lerp(b,t);r=.0019+.0007*gauss(t,.02,.05)+.0011*gauss(t,.97,.035)
  for j in range(N):
   angle=2*pi*j/N;verts.append(tuple(v+r*(cos(angle)*x+sin(angle)*y)));uv.append((j/N,t));weights.append({'bow.nock':1-t,'bow.tip.'+s:t})
 for i in range(M):
  for j in range(N):
   k=i*N+j;l=i*N+(j+1)%N;fs.append((k,l,l+N,k+N))
 mesh('Recurve • taut braided string '+s,verts,fs,stringmat,W,'bow',weights,uv,closed=False)

# Authored nocked arrow, including its actual tapered steel broadhead,
# three curved feather vanes, crest bindings, and split string notch. Its
# bone follows string and aiming direction; the attack clip hides it after release.
origin=nock;ax=Vector((0,-1,0))
pathmesh('Arrow • straight oiled ash shaft',[origin+ax*.009,origin+ax*.28,origin+ax*.563],[.0032,.0034,.003],[.0032,.0034,.003],laminate,W,'bow','bow.arrow',steps=45,n=12)
pathmesh('Arrow • brass crest binding',[origin+ax*.023,origin+ax*.031,origin+ax*.041],[.004,.005,.004],[.004,.005,.004],brass,W,'bow','bow.arrow',steps=14,n=12)
pathmesh('Arrow • forged spear-point ferrule',[origin+ax*.545,origin+ax*.568,origin+ax*.578],[.005,.007,.005],[.005,.007,.005],steel,W,'bow','bow.arrow',steps=18,n=16)
# Flattened diamond cross-section produces two sharp and distinct edges.
vv=[];ff=[]
for y,w,d in [(.563,.008,.004),(.582,.017,.006),(.605,.011,.004),(.637,.0006,.0005)]:
 for x,z in [(-w,0),(0,-d),(w,0),(0,d)]:vv.append(tuple(origin+ax*y+Vector((x,0,z))))
for i in range(3):
 for j in range(4):ff.append((i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j))
ff.append((0,3,2,1));ff.append((12,13,14,15))
o=mesh('Arrow • honed diamond blade',vv,ff,edge,W,'bow','bow.arrow',closed=True)
feather=newmat('Bow • ash-gray feather vane',(.21,.21,.19),.86)
for vane in range(3):
 an=vane*2*pi/3;radial=Vector((cos(an),0,sin(an)));side=Vector((-sin(an),0,cos(an)))
 verts=[];faces=[]
 for i in range(17):
  t=i/16;y=mix(.045,.145,t);height=.021*sin(pi*t)**.72*(1-.38*t)
  for j in range(3):
   u=j/2;verts.append(tuple(origin+ax*y+radial*(.0034+u*height)+side*(.0025*sin(pi*u)*sin(pi*t))))
  if i:
   for j in range(2):a=(i-1)*3+j;faces.append((a,a+1,a+4,a+3))
 ob=mesh('Arrow • swept feather vane '+str(vane),verts,faces,feather,W,'bow','bow.arrow',closed=False)
 for i in range(1,15,3):
  t=i/16;base=origin+ax*mix(.045,.145,t)+radial*.004;end=base+radial*(.017*sin(pi*t)**.72)+ax*.008
  pathmesh('Arrow • fine feather barb '+str(vane)+'.'+str(i),[base,base.lerp(end,.5),end],[.001,.0007,.0004],[.0009,.0006,.0004],bone,W,'bow','bow.arrow',steps=5,n=6)

# Replace the coarse weapon blade surfaces while preserving the original
# silhouettes, grip positions, slot names and rune/pommel designs.
def blade(slot,label,rows,direction='straight'):
 # rows are height, centre X, half-width, half-depth, fuller depth. A
 # stepped cross-section has independently defined cutting edges, forged face
 # and a recessed longitudinal fuller's center. Each edge is actual geometry.
 erase(lambda o:o.get('asset_set')==W and o.get('equip_slot')==slot and ('Forged '+slot+' blade' in o.name or (slot=='glaive' and 'Swept glaive blade' in o.name)))
 zz=[r[0] for r in rows];M=110
 profile=[(-1,0),(-.78,-.61),(-.45,-1),(-.27,-1),(-.14,-.53),(0,-.46),(.14,-.53),(.27,-1),(.45,-1),(.78,-.61),(1,0),(.78,.61),(.45,1),(.27,1),(.14,.53),(0,.46),(-.14,.53),(-.27,1),(-.45,1),(-.78,.61)]
 vs=[];fs=[];uv=[];mats=[];N=len(profile)
 for i in range(M+1):
  t=i/M;z=mix(zz[0],zz[-1],t);cx,w,d,fd=[interp_nonuniform(zz,[r[k] for r in rows],z) for k in range(1,5)]
  for j,(u,v) in enumerate(profile):
   yy=v*(1-fd if abs(u)<.20 else 1);vs.append((cx+w*u,-.05+d*yy,z));uv.append((j/N,t))
 for i in range(M):
  for j in range(N):
   k=i*N+j;l=i*N+(j+1)%N;fs.append((k,l,l+N,k+N));mats.append(1 if j in [0,1,8,9,10,11,18,19] else 0)
 fs.extend([tuple(reversed(range(N))),tuple(M*N+j for j in range(N))]);mats.extend([0,1])
 ob=mesh(label,vs,fs,steel if slot!='longsword' else bpy.data.materials['Iron'],W,slot,'weapon.R',uv,closed=True);ob.data.materials.append(edge)
 for p,k in zip(ob.data.polygons,mats):p.material_index=k;p.use_smooth=False if p.index>=M*N else True
 # Blade is not over-rounded: tiny edge bevel blends visible forge facets.
 bev=ob.modifiers.new('Honed cutting bevel','BEVEL');bev.width=.0008;bev.segments=2;bev.limit_method='ANGLE';bev.angle_limit=.33
 return ob
blade('longsword','Longsword • continuous hand-forged fullered blade',[(1.031,-.436,.032,.013,0),(1.064,-.436,.046,.014,.1),(1.17,-.436,.043,.013,.18),(1.39,-.436,.035,.012,.23),(1.62,-.436,.031,.011,.13),(1.78,-.436,.020,.008,.03),(1.871,-.436,.00035,.00035,0)])
blade('greatsword','Greatsword • cathedral forged fullered blade',[(1.031,-.436,.049,.017,0),(1.065,-.436,.068,.018,.06),(1.19,-.436,.072,.017,.13),(1.32,-.436,.059,.016,.18),(1.65,-.436,.052,.014,.22),(1.89,-.436,.041,.012,.11),(2.035,-.436,.024,.006,0),(2.091,-.436,.0003,.0003,0)])
blade('glaive','Glaive • curved crescent steel, sharpened outer bevel',[(1.693,-.436,.022,.012,0),(1.75,-.422,.055,.016,.06),(1.82,-.405,.087,.017,.11),(1.91,-.385,.083,.014,.12),(2.03,-.363,.060,.011,.09),(2.14,-.345,.032,.008,.05),(2.203,-.331,.0006,.0005,0)])
# Small chased shoulder fillets and guard inlays retain original styling.
for slot,width in [('longsword',.041),('greatsword',.061),('glaive',.061)]:
 z=1.063 if slot!='glaive' else 1.755;x=-.436 if slot!='glaive' else -.422
 for q in [-1,1]:
  pathmesh(slot+' • carved shoulder line '+str(q),[(x+q*.009,-.065,z),(x+q*width*.63,-.063,z+.031),(x+q*width*.76,-.06,z+.075)],[.0020,.0030,.0012],[.001,.0016,.0008],brass,W,slot,'weapon.R',steps=26,n=10)
# Real metalwork and fastening details on the existing curved shield's face.
for i in range(1,8):
 a=i/8*pi;z=1.092-.042*(1-cos(a));x=.436+.141*sin(a);yy=-.145+.021*abs(sin(a))
 for s in [-1,1]:
  cx=.436+s*(x-.436);ellipsoid('Shield • hammered perimeter rivet '+str(i)+'.'+str(s),(cx,yy,z),(.007,.004,.007),brass,W,'shield','weapon.L',seg=16,rows=9)
for s in [-1,1]:
 pts=[(.436+s*.132,-.135,1.05),(.436+s*.139,-.147,.93),(.436+s*.106,-.14,.77),(.436+s*.047,-.126,.638)]
 pathmesh('Shield • worn hammered rim '+str(s),pts,[.007,.007,.006,.0035],[.005,.005,.004,.003],edge,W,'shield','weapon.L',steps=43,n=15)
 for z in [.80,.96]:
  pts=[(.436+s*.08,-.092,z),(.436+s*.045,-.058,z+.017),(.436+s*.012,-.048,z+.015),(.436-s*.02,-.07,z)]
  pathmesh('Shield • interior leather bracing strap '+str(s)+' '+str(z),pts,[.012,.018,.017,.011],[.003,.005,.006,.003],leather,W,'shield','weapon.L',steps=32,n=14)
# A wrapped and chased grip for the spellstaff and glaive, plus authentic
# worn shaft rings and bevels around the existing soulglass head.
for slot,origin,r in [('staff',R,.020),('glaive',R,.020)]:
 for j in range(11):
  z=-.12+j*.022;pts=[origin+Vector((r*cos(k/28*2*pi),r*sin(k/28*2*pi),z+.014*k/28)) for k in range(29)]
  pathmesh(slot+' • tightly wound grip '+str(j),pts,[.0032]*29,[.0026]*29,leather,W,slot,'weapon.R',steps=38,n=10,normal=(0,0,1))
 for q in [-1,1]:
  p=origin+Vector((0,0,q*.145));pathmesh(slot+' • chased grip ferrule '+str(q),[p+Vector((0,0,-.016)),p,p+Vector((0,0,.016))],[.018,.027,.019],[.018,.027,.019],brass,W,slot,'weapon.R',steps=22,n=28)
for q in [-1,1]:
 pts=[(-.436+q*.013,-.063,1.49),(-.436+q*.035,-.069,1.57),(-.436+q*.055,-.065,1.68),(-.436+q*.036,-.061,1.78)]
 pathmesh('Staff • split filigree silver prong '+str(q),pts,[.004,.007,.006,.0015],[.003,.004,.004,.0012],edge,W,'staff','weapon.R',steps=48,n=16)
# Seat the pre-existing narrow runic inlays against the new fullered face.
for o in bpy.data.objects:
 if o.type=='MESH' and o.get('asset_set')=='weapons' and o.get('equip_slot') in ('longsword','greatsword') and ('Individual blade rune' in o.name or 'Longitudinal fuller inlay' in o.name):
  for v in o.data.vertices:v.co.y+=.005 if o.get('equip_slot')=='greatsword' else .006
# The native master is still fully editable: each refined weapon part retains
# the slot, original shared rig and texture/material assignments.
scene['armory_refinement']='Artist-designed recurve with independently weighted limb tips and nock; continuous honed forged weapon profiles, real bindings and chased hardware.'
print('ARMORY SCULPT COMPLETE',flush=True)

if '--' in sys.argv:bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
