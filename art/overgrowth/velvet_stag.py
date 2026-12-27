"""Glaze the original six-legged Moss Beetle in blue-black enamel.
Edit once on the Lantern Maple bestiary. Preserve all existing limb, jaw,
wing and abdomen surfaces, the animation rig and the other five creatures.
"""
import bpy,bmesh,sys,array,hashlib,json
from pathlib import Path
from mathutils import Vector,Matrix
from math import pi,cos,sin
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sculpt_kit as sk
from sculpt_kit import col,mix,grade,gauss,clamp,smooth,cat,path,mesh,ellipsoid,loft
out=Path(sys.argv[sys.argv.index('--')+1])
scene=bpy.context.scene
rigs={r['creature']:r for r in scene.objects if r.type=='ARMATURE' and r.get('creature')}
assert len(rigs)==6
assert rigs['mossling'].get('warden_leaf_beard')
assert rigs['walking_sapling'].get('lantern_maple')
rig=rigs['moss_beetle']
assert rig.get('regular_finish_v1') and not rig.get('velvet_stag')
def parts(r):return [o for o in r.children_recursive if o.type=='MESH']
def bounds(objects):
 low=Vector((1e5,)*3);high=-low
 for o in objects:
  for v in o.data.vertices:
   p=o.matrix_local@v.co
   for k in range(3):low[k]=min(low[k],p[k]);high[k]=max(high[k],p[k])
 return low,high
def buffer(items,key,n,data='f'):
 a=array.array(data,[0])*(len(items)*n);items.foreach_get(key,a);return a.tobytes()
def digest(o,structure=False):
 m=o.data;h=hashlib.sha256()
 h.update(buffer(m.vertices,'co',3));h.update(buffer(m.loops,'vertex_index',1,'i'))
 h.update(buffer(m.polygons,'material_index',1,'i'))
 if not structure:
  for t in m.materials:h.update(t.name.encode())
 for a in m.uv_layers:h.update(buffer(a.data,'uv',2))
 if not structure:
  for a in m.color_attributes:h.update(buffer(a.data,'color',4))
 for v in m.vertices:
  for q in v.groups:h.update(array.array('f',[q.group,q.weight]).tobytes())
 return h.hexdigest()
def skeleton():
 return {k:[(b.name,b.parent.name if b.parent else '',tuple(tuple(v) for v in b.matrix_local)) for b in r.data.bones] for k,r in rigs.items()}
def tracks():
 return {k:[(t.name,tuple((s.action.name,tuple(s.action.frame_range),s.frame_start,s.frame_end) for s in t.strips)) for t in r.animation_data.nla_tracks] for k,r in rigs.items()}
bpy.context.view_layer.update()
old=parts(rig);bb=bounds(old);bones=skeleton();clips=tracks()
assert all(len(c)==3 for c in clips.values())
other={o.name:digest(o) for r in rigs.values() if r!=rig for o in parts(r)}
retained=('black cuticle abdomen','abdominal interlocking rib','sculpted divided elytron','curved carved mandible','inner tooth','articulated leg','needle root toe','dorsal fern stem')
kept={o.name:digest(o,True) for o in old if any(n in o.name for n in retained)}
for o in old:
 if o.name not in kept:
  me=o.data;bpy.data.objects.remove(o,do_unlink=True)
  if not me.users:bpy.data.meshes.remove(me)
sk.RIG=rig;sk.COL=rig.users_collection[0];sk.PREFIX='moss_beetle';sk.PARTS=[]
sk.MATS.update({m.name:m for m in bpy.data.materials})
shell=sk.material('Overgrowth • Blue black enamel',.34,.20)
paint=sk.material('Overgrowth • Velvet moss and jade fronds',.77,.007)
def fitted(o):
 o['fitted_finish']=True;return o
def S(a,b,v):return smooth((v-a)/(b-a))
def vane(name,stations,normal,tone,bone,leaf=True,vein=False,phase=0.,steps=13):
 # Sweep a rolled, split cross section. The narrow hem, displaced midrib
 # and alternating facets are readable at distance without a texture map.
 pp=[Vector(p[:3]) for p in stations];ww=[p[3] for p in stations];dd=[p[4] for p in stations]
 sections=[(-1,0),(-.91,.38),(-.66,.55),(-.39,.68),(-.12,.64),(0,1.04),(.09,.76),(.40,.52),(.66,.57),(.91,.27),(1,0),(.83,-.33),(.52,-.44),(0,-.80),(-.64,-.56),(-.90,-.32)]
 if leaf:sections=[(-1,0),(-.84,.24),(-.42,.53),(-.07,.87),(0,1.14),(.09,.81),(.49,.36),(.86,.12),(1,0),(.63,-.39),(0,-.52),(-.58,-.36)]
 count=len(sections);p=[];f=[];uv=[];colors=[];weights=[];prev=None
 for i in range(steps+1):
  t=i/steps;center=cat(pp,t);d=(cat(pp,min(1,t+.003))-cat(pp,max(0,t-.003))).normalized()
  n=Vector(normal);n=(n-d*d.dot(n)).normalized();side=d.cross(n).normalized()
  if prev is not None and side.dot(prev)<0:side=-side;n=-n
  assert side.length>.8,name
  prev=side;w=max(.001,cat(ww,t));h=max(.001,cat(dd,t))
  for j,(u,v) in enumerate(sections):
   ridge=gauss(u,0,.095);rim=abs(u)**5
   fork=gauss(t,.69,.135)*gauss(u,-.89,.14)+gauss(t,.82,.088)*gauss(u,.91,.10)
   offset=w*(u*(1-.22*fork)+.12*sin(pi*t)*sin(phase+t*3.1))
   fold=h*(v+.25*u*sin(t*4.6+phase)+.12*sin(pi*t)*u*u)
   q=center+side*offset+n*fold
   p.append(q);uv.append((j/count,t));weights.append(bone(q,t) if callable(bone) else {bone:1})
   light=clamp(.38+.30*sin(pi*(t-.125))+.22*v-.26*u+.06*sin(t*10+phase+u*3))
   ink=mix('#102c25' if leaf else '#07212d',tone,.14+.86*light)
   if leaf:
    ink=mix(ink,'#c5e17b',(.38 if vein else .22)*ridge+.10*max(0,-u))
    ink=grade(ink,.67+.46*S(0,.52,t)+.13*S(.86,1,t))
   else:
    cut=gauss(u,.40,.11)*S(.27,.48,t)*(1-S(.72,.84,t))+.55*gauss(u,-.39,.10)*S(.46,.69,t)
    ink=mix(ink,'#5a9ca9',.22*ridge+.16*gauss(u,-.66,.13))
    ink=grade(ink,(1-.56*cut)*(.78+.30*S(.08,.56,t)))
   colors.append(grade(ink,1-.55*rim if v>=0 else .36))
   if i:
    a=(i-1)*count+j;b=(i-1)*count+(j+1)%count;f.append((a,b,b+count,a+count))
 f.extend([tuple(reversed(range(count))),tuple(steps*count+j for j in range(count))])
 return mesh(name,p,f,paint if leaf else shell,weights,colors,uv)
# Keep the actual articulated roots, toe fans, overlapping teeth, shell,
# rear fern stem and abdominal ribs. Paint in the mesh's local frame.
for name in kept:
 o=bpy.data.objects[name];me=o.data
 moss='dorsal fern' in name
 me.materials[0]=paint if moss else shell
 pigment=me.color_attributes['Pigment'].data
 uv=me.uv_layers.active.data
 coords=[None]*len(me.vertices)
 for l in me.loops:coords[l.vertex_index]=tuple(uv[l.index].uv)
 for v in me.vertices:
  x,y,z=v.co;u,t=coords[v.index];a=u*2*pi
  if 'elytron' in name:
   rim=gauss(z,.296,.046)
   ink=mix('#0a0b17','#143a50',S(.22,.68,z))
   ink=mix(ink,'#3b7a80',.45*rim+.32*gauss(abs(x),.042,.018))
   ink=grade(ink,.64+.17*cos(y*11+u*4)+.19*cos(9*a+t*13))
  elif 'curved carved mandible' in name:
   # Dark bases run into an ivory cutting edge, leaving the full original
   # silhouette and independent jaw action at both levels of detail.
   ink=mix('#132238','#188183',S(.06,.47,t))
   ink=mix(ink,'#dfa150',S(.46,.54,t));ink=mix(ink,'#ffdda0',S(.57,.89,t))
   ink=grade(ink,(.76+.21*sin(a)+.05*cos(a*7))*(1-.57*gauss(t,.448,.039)))
  elif 'inner tooth' in name:
   ink=mix('#e19044','#ffe5a0',.19+.77*t)
  elif 'articulated leg' in name:
   q=gauss(t,.39,.12)
   ink=mix('#101125','#173d53',S(.04,.37,z))
   ink=mix(ink,'#ca843c',.57*gauss(t,.425,.037))
   ink=grade(ink,(.66+.36*q+.20*cos(a*2)))
  elif 'needle root' in name:
   ink=mix('#532532','#efa849',S(.04,.58,t))
  elif moss:ink=mix('#093b35','#6aa649',S(.55,.78,z))
  else:ink=mix('#13101e','#223b53',S(.15,.44,z))
  pigment[v.index].color=(*ink,1)
 me.update()
# Sculpt a high forehead with two broad orbital dishes. Lift the entire
# face clear of the working mandibles but leave the jaw hinges enclosed.
def sculpture(x,y,z,a,t):
 side=abs(x);front=max(-sin(a),0)**1.2
 bowl=gauss(side,.161,.087)*gauss(z,.429,.085)
 nose=gauss(x,0,.065)*gauss(z,.409,.103)
 y+=front*(.048*bowl-.032*nose-.020*gauss(side,.143,.068)*gauss(z,.331,.049))
 return x,y,z+.009*sin(a*4+.3)*gauss(z,.532,.048)
def varnish(p,a,t,g):
 x,y,z=p;front=max(-sin(a),0);u=abs(x)
 base=mix('#090b1a','#182b3e',S(.24,.57,z))
 sheen=gauss(u+.035*cos(z*23),.078,.025)*S(.35,.54,z)
 base=mix(base,'#27938c',.46*sheen)
 line=gauss(x,0,.012)*S(.32,.55,z)
 return grade(base,(.86+.12*sin(a*9+t*3)+.12*front-.12*g)*(1-.59*line))
loft('Ebon brow shield',[(.143,0,-.302,.072,.073),(.206,0,-.353,.182,.169),(.291,0,-.377,.246,.211),
 (.393,0,-.349,.283,.211),(.483,-.003,-.313,.249,.202),(.550,-.007,-.261,.195,.163),
 (.572,.002,-.236,.091,.093),(.581,.003,-.214,.032,.031)],shell,'#283854','head',n=64,m=49,relief=.043,sculpt=sculpture,paint=varnish)
def eye(s):
 # Wrap each topaz lens out to the cheek. Its optical axis splits the
 # difference between a frontal charge and the lateral camera approach.
 c=Vector((s*.165,-.497,.420))
 n=Vector((s*.596,-1,.763)).normalized();u=Vector((0,0,1)).cross(n).normalized();v=n.cross(u).normalized()
 w=.118;h=.108;nn=29
 radii=[.005,.304,.534,.61,.649,.714,.791,.856,.883,.904,.975,1.,.90,.45,.02]
 verts=[];uv=[];colors=[];faces=[]
 for i,r in enumerate(radii):
  for j in range(nn):
   a=j*2*pi/nn;X=r*cos(a);Y=r*sin(a);drop=max(0,1-r*r)
   light=clamp(.39-.62*sin(a)+.08*cos(a*2-.71))
   x=w*(X-s*.061*drop);z=h*(Y+.082*drop+.095*s*X)
   dep=.011+.061*drop**.75 if i<=11 else -.019 if i==12 else -.048
   verts.append(c+u*x+v*z+n*dep);uv.append((.5+.47*X,.5+.47*Y))
   if i<=3:ink=mix('#070f22','#242440',light*.65)
   elif i<9:
    ink=mix('#c33927','#ffad25',light)
    ink=mix(ink,'#ffef82',.77*gauss(r,.709,.128)*gauss(sin(a),-.91,.4))
    ink=mix(ink,'#843028',.51*S(.795,.884,r))
    ink=grade(ink,.94+.13*cos(j*2.13)+.10*light)
   else:ink=col('#0d1422' if i<12 else '#161729')
   colors.append(ink)
   if i:
    k=(i-1)*nn+j;l=(i-1)*nn+(j+1)%nn;faces.append((k,l,l+nn,k+nn))
 last=(len(radii)-1)*nn;faces.extend([tuple(reversed(range(nn))),tuple(last+j for j in range(nn))])
 mesh('Topaz lens '+str(s),verts,faces,sk.GLOSS(),'head',colors,uv)
 basis=Matrix((u,v,n)).transposed()
 for i,(x,z,r,tone) in enumerate([(-.028,.034,.023,'#fffdec'),(.018,-.023,.007,'#ffcb81')]):
  dep=.011+.061*(1-(x/w)**2-(z/h)**2)**.75
  ellipsoid('Headlight %s.%s'%(s,i),c+x*u+z*v+n*(dep+.005),(r,r*.93,.008),sk.GLINT(),tone,'head',n=12,m=6,rot=basis)
 # Thin rolled rim just behind the whole eye, in the local optical plane.
 rim=[]
 for q in range(10):
  a=-.20+(pi+.47)*q/9
  rim.append(c+u*(w*1.05*cos(a))+v*(h*(1.049*sin(a)+s*.095*cos(a)))+n*.002)
 path('Raised lens rim '+str(s),rim,[.004,.016,.020,.020,.016,.004],[.005,.014,.021,.018,.017,.006],
  shell,'#154659','head',steps=17,n=8,normal=n,relief=.02)
for s,k in [(-1,'L'),(1,'R')]:
 eye(s)
 # Mandible cutters in relief, tied to the original moving jaw bones.
 vane('Incised cutter '+k,[(s*.14,-.472,.31,.009,.006),(s*.201,-.528,.310,.045,.023),
   (s*.263,-.615,.276,.044,.021),(s*.278,-.687,.247,.026,.014),(s*.253,-.738,.228,.003,.003)],
   (s*.25,-.16,1),'#28717b','jaw'+k,leaf=False,phase=s*.42)
 vane('Flared cheek '+k,[(s*.194,-.307,.422,.022,.017),(s*.243,-.366,.383,.052,.043),
  (s*.264,-.445,.344,.047,.026),(s*.251,-.511,.301,.006,.008)],
  (s*.60,-1,.23),'#2c7974','head',leaf=False,phase=s*.17)
 # Sweep the feelers up and out away from the charged-up eyes.
 path('Swept feeler '+k,[(s*.119,-.346,.519),(s*.19,-.36,.578),(s*.287,-.394,.637),
  (s*.341,-.423,.677),(s*.356,-.449,.714)],[.036,.029,.021,.019,.011],[.033,.026,.021,.017,.010],
  shell,'#307687','head',steps=18,n=9,normal=(0,-1,.43),relief=.049)
 vane('Saffron club '+k,[(s*.317,-.415,.657,.009,.011),(s*.349,-.435,.687,.033,.030),
  (s*.365,-.453,.727,.050,.041),(s*.364,-.463,.762,.016,.017)],
  (.18*s,-1,.40),'#ffd254','head',leaf=True,vein=True,phase=s*.17)
 # Jointed, split-edged greaves open at the ankle.
 for j,(y,dy,dx) in enumerate([(-.24,-.24,.52),(.035,-.015,.56),(.28,.22,.51)]):
  b=Vector((s*(.39+(.025 if j==1 else 0)),y+dy*.55,(.365,.375,.335)[j]))
  c=Vector((s*dx,y+dy,.065));e=Vector((s*.216,y,(.29,.30,.26)[j]))
  vane('Overlapping knee cap '+k+str(j),[(*e,.023,.016),
    (*(e.lerp(b,.47)+Vector((s*.022,-.021,.052))),.062,.037),
    (*(b+Vector((s*.022,-.023,.032))),.058,.040),
    (*(b.lerp(c,.193)+Vector((s*.042,-.023,.019))),.005,.006)],
    (s*.57,-.52,1),'#2d7062','leg'+k+str(j),leaf=False,phase=s*.31*j)
  vane('Tibia blade '+k+str(j),[(*(b+Vector((s*.009,-.011,.015))),.017,.010),
    (*(b.lerp(c,.28)+Vector((s*.044,-.017,.012))),.048,.033),
    (*(b.lerp(c,.72)+Vector((s*.036,-.013,.009))),.036,.023),
    (*(c+Vector((s*.012,-.008,.002))),.004,.005)],
    (s*.91,-.82,.22),'#163d5a','shin'+k+str(j),leaf=False,phase=.3*j)
path('Little carved smile',[(-.072,-.576,.348),(-.036,-.597,.339),(.004,-.605,.341),(.041,-.601,.337),(.074,-.575,.346)],
  [.002,.009,.008,.008,.002],[.003,.008,.007,.009,.002],sk.MATTE(),'#0d1523','head',steps=15,n=8,relief=.015)
# Follow the actual preserved elytron contours, including their hand-warped
# curvature. No volume sampling, particle scatter or surface cutouts.
wings={s:bpy.data.objects[next(k for k in kept if k.endswith('elytron '+str(s)))] for s in [-1,1]}
for o in wings.values():assert len(o.data.vertices)==2*39*23
def skin(s,u,v):
 pts=wings[s].data.vertices
 a=clamp(u)*22;b=clamp(v)*38;i=min(21,int(a));j=min(37,int(b));t=a-i
 def row(y):return pts[y*23+i].co.lerp(pts[y*23+i+1].co,t)
 return row(j).lerp(row(j+1),b-j)
def surface(s,u,v):
 point=skin(s,u,v)
 across=(skin(s,u+.075,v)-skin(s,u-.075,v)).normalized()
 length=(skin(s,u,v+.057)-skin(s,u,v-.057)).normalized()
 n=across.cross(length).normalized()*s
 assert n.length>.95
 return point,n
def moss(s,i,u,v,w,l,h,tone,phase):
 # A scalloped cushion with its underside following the enamel, a shadowed
 # skirt and cut grooves sweeping into the central whorl.
 nn=19
 section=[(.033,.94),(.31,1.03),(.59,.86),(.82,.68),(1.,.29),(.958,-.13),(.49,-.29),(.018,-.32)]
 verts=[];colors=[];faces=[];uv=[]
 for k,(r,z) in enumerate(section):
  for j in range(nn):
   a=j*2*pi/nn
   wave=a+phase+.4*r
   groove=.5+.5*sin(7*wave+.36*sin(3*a))
   R=r*(.89+.19*groove+.09*sin(3*wave)+.09*sin(4*wave))
   x=R*cos(a);y=R*sin(a)
   pos,n=surface(s,u+w*x,v+l*y)
   verts.append(pos+n*h*(z+.23*groove*r+.1*x))
   uv.append((.5+.39*x,.5+.39*y))
   ink=mix('#062735',tone,clamp(.17+.66*z+.24*groove+.19*y))
   ink=mix(ink,'#94d57e',.31*S(.82,1.02,z)*S(.48,.9,groove))
   colors.append(grade(ink,.65+.25*groove+.18*r))
   if k:
    b=(k-1)*nn+j;c=(k-1)*nn+(j+1)%nn;faces.append((b,c,c+nn,b+nn))
 last=(len(section)-1)*nn;faces.extend([tuple(reversed(range(nn))),tuple(last+j for j in range(nn))])
 return mesh('Moss hummock %s.%s'%(s,i),verts,faces,paint,'body',colors,uv)
bed=[(.22,.21,.19,.142,.058,'#218988'),(.21,.42,.195,.173,.097,'#1b8b71'),
 (.19,.62,.166,.155,.081,'#348d63'),(.206,.792,.144,.112,.063,'#168273'),
 (.426,.30,.155,.114,.071,'#187570'),(.456,.534,.109,.127,.054,'#106172'),
 (.393,.696,.121,.109,.047,'#2f8e78'),(.635,.411,.118,.091,.043,'#136872')]
def blade(s,i,u,v,du,dv,raiseBy,width,tone):
 a,n=surface(s,u,v);f,q=surface(s,u+du,v+dv)
 mid=(a+f)*.5;end=f+q*raiseBy
 p=a+n*.028;normal=(n+q).normalized()
 guide=normal+Vector((.21*s,.04,.37))
 vane('Velvet fern %s.%s'%(s,i),[(*p,.004,.005),(*(mid+normal*raiseBy*.98),width,.017),
   (*(end.lerp(mid,.24)+normal*.031),width*.78,.009),(*end,.002,.003)],guide,tone,'body',leaf=True,vein=i%3==0,phase=i*.73,steps=8)
blades=[
 (.155,.164,.258,.103,.103,.039),(.217,.224,.067,.188,.129,.049),
 (.134,.26,-.119,.214,.105,.041),(.158,.379,.265,.068,.147,.049),
 (.184,.395,.106,.199,.139,.047),(.092,.412,-.081,.19,.121,.051),
 (.267,.441,.229,.121,.086,.059),(.389,.311,.16,.137,.124,.045),
 (.195,.533,.218,.122,.135,.055),(.223,.575,.053,.211,.116,.06),
 (.122,.625,-.112,.134,.090,.051),(.181,.703,.223,.144,.084,.041),
 (.249,.744,.074,.156,.062,.042),(.391,.684,.157,.127,.093,.041),
 (.458,.505,.189,-.075,.095,.039),(.543,.379,.174,.084,.088,.038),
 (.203,.273,.315,.031,.092,.043),(.062,.669,.199,.187,.126,.046)]
for s in [-1,1]:
 for i,(u,v,w,l,h,tone) in enumerate(bed):
  moss(s,i,u,v+.013*sin(i+s),w,l,h,tone,i*.51+s*.23)
 for i,(u,v,du,dv,h,w) in enumerate(blades):
  v+=.023*cos(i*2.11+s*.78)
  blade(s,i,u,v,du,dv,h,w,['#5ab578','#238669','#0a826e','#167461','#449944','#389d67'][(2*i+s+i//4)%6])
# Raised saffron freckles sit on the exposed outer bands. A pin of deeper
# orange grades into honey around the curve. Preserve them in the LOD reserve.
def drop(label,p,n,r,bone='body'):
 n=Vector(n).normalized();u=Vector((0,0,1)).cross(n).normalized();v=n.cross(u).normalized()
 frame=Matrix((u,v,n)).transposed()
 tone='#ffb921' if r>=.024 else '#ff8c33'
 def amber(p,a,t,g):return mix(tone,'#88261f',S(.38,.77,t))
 fitted(ellipsoid('Amber freckle '+label,p,(r,r*.89,r*.34),paint,tone,bone,n=9,m=5,rot=frame,paint=amber))
for s in [-1,1]:
 spots=[(.713,.262,.035),(.804,.333,.016),(.694,.547,.034),(.787,.604,.022),
   (.637,.721,.027),(.524,.809,.017),(.449,.889,.025)]
 for j,(u,v,r) in enumerate(spots):
  p,n=surface(s,u,v);drop('%s.%s'%(s,j),p+n*.004,n,r)
 for j,(x,y,z,r) in enumerate([(.048,-.494,.508,.019),(.087,-.457,.528,.014)]):
  drop('brow %s.%s'%(s,j),Vector((s*x,y,z)),(s*.24,-1,.72),r,'head')
# Continue the original curl on the articulated fern stem. The eye and
# leg silhouettes remain open from all three approach directions.
for s in [-1,1]:
 for j,(x,y,z,dx,dy,dz) in enumerate([(.026,-.075,.677,.138,-.043,.075),(.040,-.06,.713,.114,.019,.064),(.061,-.047,.762,.072,-.018,.018)]):
  vane('Velvet fern tip %s.%s'%(s,j),[(x,y,z,.005,.004),(x+s*dx*.34,y+dy*.37,z+dz*.45,.039-j*.006,.012),
   (x+s*dx*.81,y+dy*.81,z+dz*.86+.011,.026-j*.004,.010),(x+s*dx,y+dy,z+dz,.003,.002)],
   (s*.27,-1,.63),'#7ec849' if j==1 else '#4cae55','antenna',leaf=True,vein=True,phase=s*.26+j,steps=9)
bpy.context.view_layer.update()
created=list(sk.PARTS)
for o in created:
 if "Velvet fern" in o.name:
  for v in o.data.vertices:
   if v.co.z>.685:v.co.z=.685+.835*(v.co.z-.685)
  o.data.update()
bb2=bounds(parts(rig))
drift=max(abs(k[i]-j[i]) for k,j in zip(bb,bb2) for i in range(3))
print('VELVET STAG EXTENTS',bb,bb2,drift,flush=True)
assert drift<.00001 and abs(bb[0].z-bb2[0].z)<.00001
faceTris=0;st=0
for o in created:
 m=o.data;bm=bmesh.new();bm.from_mesh(m)
 assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume(signed=True))>1e-10,o.name
 bm.free()
 assert all(v.groups and abs(sum(q.weight for q in v.groups)-1)<.0002 for v in m.vertices),o.name
 assert all(g.name in rig.data.bones for g in o.vertex_groups)
 assert m.uv_layers.active and m.color_attributes.get('Pigment')
 if m.materials[0] not in (shell,paint):faceTris+=sum(len(p.vertices)-2 for p in m.polygons)
 st+=sum(len(p.vertices)-2 for p in m.polygons)
print('VELVET STAG WORK',len(created),st,faceTris,flush=True)
assert faceTris<=3300
assert all(digest(bpy.data.objects[n])==d for n,d in other.items())
assert all(digest(bpy.data.objects[n],True)==d for n,d in kept.items())
assert clips==tracks() and bones==skeleton()
rig['velvet_stag']=True
audit=dict(repaintedOriginalMeshes=len(kept),newClosedParts=len(created),newTriangles=st,permanentFaceTriangles=faceTris,
 maxBoundsDrift=drift,originalFloorExact=True,originalSkeletonExact=True,armatureBones=len(bones['moss_beetle']),
 originalActions=[a.name for a in bpy.data.actions if a.name.startswith('moss_beetle • ')],untouchedSpecies=5,
 restOfBestiaryMeshes=len(other),fernBlades=sum('Velvet fern' in o.name for o in created),
 amberFreckles=sum('Amber freckle' in o.name for o in created),eyepieces=sum('Topaz lens' in o.name for o in created),
 antennae=sum('Saffron club' in o.name for o in created))
print('VELVET STAG AUDIT '+json.dumps(audit),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
