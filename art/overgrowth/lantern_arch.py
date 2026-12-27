"""Retain the existing weathered arch, ivy, sculpted seals and broken crown.
Fit a chapel's last hanging light and chased antlerwork into its two
surviving halves. The trees use their existing folded leaves and vascular maps.
Run once on the original Cathedral Grove / Ashen Recurve master."""
import bpy,bmesh,sys,array,hashlib,json
from mathutils import Vector
from math import pi,sin,cos
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sculpt_kit import col,grade,mix,smooth,clamp,cat,material
out=Path(sys.argv[sys.argv.index('--')+1])
scene=bpy.context.scene
roots={r['landmark']:r for r in bpy.data.objects if r.get('landmark')}
assert len(roots)==12
root=roots['weathered_shrine']
trees=[roots['ancient_oak'],roots['twisted_oak']]
assert not root.get('votive_ironwork')
def parts(r):return [o for o in r.children if o.type=='MESH']
def vecbuf(c,a,n):
 b=array.array('f',[0])*(len(c)*n);c.foreach_get(a,b);return b.tobytes()
def sig(o,paint=True):
 m=o.data;h=hashlib.sha256()
 h.update(vecbuf(m.vertices,'co',3));h.update(vecbuf(m.loops,'vertex_index',1))
 for l in m.uv_layers:h.update(vecbuf(l.data,'uv',2))
 for mat in m.materials:h.update(mat.name.encode())
 if paint:
  for a in m.color_attributes:h.update(vecbuf(a.data,'color',4))
 return h.hexdigest()
def bounds(r):
 lo=Vector((1e6,)*3);hi=-lo
 for o in parts(r):
  for v in o.bound_box:
   q=o.matrix_local@Vector(v)
   for j in range(3):
    lo[j]=min(lo[j],q[j]);hi[j]=max(hi[j],q[j])
 return lo,hi
bpy.context.view_layer.update()
bounds0={k:bounds(r) for k,r in roots.items()}
old={o.name:sig(o) for r in roots.values() for o in parts(r)}
shape0={o.name:sig(o,False) for r in (root,*trees) for o in parts(r)}
changed=set();accents=[]
metal=material('Overgrowth • old gold and vitreous enamel',.45,.38)
# One painted warm core, without any new lights, sprite or post-process.
glass=material('Overgrowth • surviving amber heart',.29,.07)
bs=glass.node_tree.nodes.get('Principled BSDF')
bs.inputs['Emission Color'].default_value=(1.0,.39,.064,1.0)
bs.inputs['Emission Strength'].default_value=.78
def solid(name,verts,faces,colors,uv,mat=metal,rounded=False):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 assert all(e.is_manifold for e in bm.edges) and abs(bm.calc_volume(signed=True))>1e-10,name
 bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new('Sanctuary • '+name,me);root.users_collection[0].objects.link(o);o.parent=root
 me.materials.append(mat);a=me.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');me.color_attributes.active_color=a
 for i,c in enumerate(colors):a.data[i].color=(*col(c),1)
 layer=me.uv_layers.new(name='UVMap')
 for l in me.loops:layer.data[l.index].uv=uv[l.vertex_index]
 for p in me.polygons:p.use_smooth=rounded
 o['votive_ironwork']=True;accents.append(o)
 return o
def loft(name,rows,material=metal,ribs=10):
 # z, center x/y, radius x/y, paint, phase. Sharp shoulders and facets
 # survive lower mobile LOD better than smooth rotational primitives.
 vv=[];cc=[];uv=[];ff=[]
 for i,(z,x,y,rx,ry,c,phase) in enumerate(rows):
  for j in range(ribs):
   a=j*2*pi/ribs+phase
   vv.append((x+rx*cos(a),y+ry*sin(a),z))
   cc.append(grade(c,.90+.09*cos(a*3-1)+.05*cos(a*2)))
   uv.append((j/ribs,i/(len(rows)-1)))
   if i:
    a0=(i-1)*ribs+j;b=(i-1)*ribs+(j+1)%ribs;ff.append((a0,b,b+ribs,a0+ribs))
 ff+=[tuple(reversed(range(ribs))),tuple((len(rows)-1)*ribs+j for j in range(ribs))]
 return solid(name,vv,ff,cc,uv,material)
def chased(name,profile,base='#c68940',edge='#f3d494',steps=10,n=6,rounded=False):
 # Artistic control points are x / y / z / width / depth. Each section
 # has a narrow raised arris with individually weathered gold faces.
 v=[];c=[];f=[];uv=[]
 points=[Vector(q[:3]) for q in profile];width=[q[3] for q in profile];depth=[q[4] for q in profile]
 for i in range(steps+1):
  t=i/steps;p=cat(points,t);d=(cat(points,min(1,t+.006))-cat(points,max(0,t-.006))).normalized()
  up=Vector((0,-1,0));side=d.cross(up).normalized();face=side.cross(d).normalized()
  assert side.length>.5,name
  for j in range(n):
   a=j*2*pi/n
   w=max(.002,cat(width,t));h=max(.002,cat(depth,t));q=p+side*(w*sin(a))+face*(h*cos(a))
   v.append(q);uv.append((j/n,t));tarnish=.76+.18*sin(t*6)+.06*cos(t*9+j*2)
   c.append(grade(mix(base,edge,max(0,cos(a))**3*.95),tarnish if j else 1.))
   if i:
    ia=(i-1)*n+j;ib=(i-1)*n+(j+1)%n;f.append((ia,ib,ib+n,ia+n))
 f.extend([tuple(reversed(range(n))),tuple(steps*n+j for j in range(n))])
 return solid(name,v,f,c,uv,metal,rounded)
def plume(name,side,x,z,dx,dz,width,deep=.268):
 # A sweeping cut feather, with its tip turning up into the arch.
 s=side
 chased(name,[(s*x,-deep,z,.008,.010),(s*(x+.38*dx),-deep-.022,z+.24*dz,width,.022),
     (s*(x+.78*dx),-deep-.035,z+.50*dz,width*.66,.017),
     (s*(x+dx),-deep-.018,z+dz,.003,.004)],'#965a2d','#f7d691',steps=7)
def banner(s):
 # Thread the two independently shaped, folded enamel strips through
 # the stone shoulder. Front and back share a thick closed frayed edge.
 v=[];f=[];c=[];uv=[];m,n=8,16
 for face in (0,1):
  for i in range(n+1):
   t=i/n
   for j in range(m+1):
    u=j/m;l=2*u-1
    width=.080-.018*t+.009*sin(t*3.4)
    x=s*(.705+.057*sin(t*4.4+.2)+.036*t+l*width)
    y=-.272-.052*sin(t*pi*.78)-.024*sin(t*4.4+u*7.4+s*.4)-.010*sin(u*13.2-t*3.8)+.012*face
    z=1.498-(.77 if s<0 else .57)*t+.025*l*t+.052*abs(l)*t**4
    z+=t**9*(.045 if j in (2,5) else -.014 if j==4 else 0)
    v.append((x,y,z));uv.append((u,t))
    border=j in (0,m) or i==n-1
    hue='#f0c480' if border else '#bd3c38' if s<0 else '#8f2740'
    val=.54+.42*(.5+.5*sin(t*4.4+u*7.4+s*.4))+.08*cos(u*13.2-t*3.8)
    c.append(grade(hue,val if not face else val*.63))
    if i and j:
     a=len(v)-1;f.append((a-m-2,a-m-1,a,a-1))
 N=(m+1)*(n+1);edge=list(range(m+1))+[i*(m+1)+m for i in range(1,n+1)]+[n*(m+1)+j for j in range(m-1,-1,-1)]+[i*(m+1) for i in range(n-1,0,-1)]
 for i,a in enumerate(edge):
  b=edge[(i+1)%len(edge)];f.append((a,b,b+N,a+N))
 solid('Fractured prayer strip '+str(s),v,f,c,uv,metal,True)
# The rods stop at the broken halves of the real voussoirs. The original
# missing stone remains absent, leaving sky above the suspended flame.
for s in (-1,1):
 banner(s)
 chased('Antler band '+str(s),[(s*.476,-.192,1.389,.022,.027),(s*.51,-.251,1.571,.055,.033),(s*.474,-.24,1.739,.042,.023),
    (s*.348,-.23,1.936,.046,.029),(s*(.096 if s>0 else .253),-.204,2.118 if s>0 else 2.008,.013,.022)],steps=16)
 chased('Umber shoulder set '+str(s),[(s*.379,-.224,1.572,.017,.041),(s*.471,-.274,1.539,.037,.044),(s*.672,-.28,1.505,.056,.034),(s*.823,-.259,1.570,.031,.030),(s*.862,-.18,1.60,.010,.015)],'#754729','#f1c273',steps=12)
 plume('Antler side tine '+str(s),s,.496,1.59,.293,.437,.064)
 plume('Antler upper tine '+str(s),s,.452,1.743,.051,.364,.041,.241)
 plume('Antler cheek '+str(s),s,.52,1.558,.351,.238,.049)
 chased('Fitted pilaster stalk '+str(s),[(s*.515,-.163,.368,.010,.014),(s*.532,-.238,.551,.032,.020),(s*.569,-.229,.925,.021,.024),(s*.504,-.229,1.239,.017,.022),(s*.48,-.27,1.52,.046,.038)],'#83522c','#f1c67e',steps=14)
 plume('Gilded stem blade '+str(s),s,.558,.810,-.103,.366,.041,.241)
 # Each banner pivots from a broad, octagonal, vitreous clasp.
 loft('Votive clasp '+str(s),[(z,s*.701,y,rx,ry,c,0) for z,y,rx,ry,c in [
   (1.399,-.300,.011,.008,'#ad7636'),(1.469,-.311,.075,.036,'#ce9143'),(1.53,-.32,.085,.047,'#ffdc89'),(1.58,-.304,.051,.028,'#e6ae5f'),(1.613,-.25,.017,.018,'#986536')]],ribs=8)
# The central asymmetrical pendant hangs from the surviving right stone.
# Its shackle actually enters the stone, with no bridge across the gap.
chased('Forest chain and eye',[(.148,-.14,2.10,.026,.048),(.133,-.261,1.986,.023,.022),(.085,-.286,1.926,.023,.024),(.084,-.288,1.775,.017,.019)],'#704627','#f3c978',steps=10)
X=.084;Y=-.286
def pendant(name,levels,mat=metal,segments=10):
 return loft(name,[(z,X,Y,r,r*.82,color,a) for z,r,color,a in levels],mat,segments)
pendant('Thorn lantern cap',[(1.603,.115,'#83572b',.07),(1.633,.174,'#d19a47',0),(1.656,.166,'#ffe4a8',0),(1.701,.098,'#805426',.06),(1.75,.061,'#dda04e',.22),(1.803,.025,'#daa661',.17)])
pendant('Warm suspended seed',[(1.262,.018,'#c57825',0),(1.368,.086,'#fead33',0),(1.481,.125,'#fffac6',.07),(1.575,.121,'#ffdb80',.09),(1.622,.081,'#ea7030',.13)],glass)
pendant('Bronze finial',[(1.123,.009,'#daa350',.18),(1.226,.052,'#d09341',0),(1.265,.063,'#80592f',0),(1.299,.079,'#f2c677',0),(1.315,.057,'#a45929',.11)])
for s in (-1,1):
 chased('Seed cage '+str(s),[(X,-.276,1.20,.018,.022),(X+s*.104,-.284,1.347,.014,.021),(X+s*.153,-.305,1.492,.023,.016),(X+s*.137,-.287,1.642,.025,.024)],'#754728','#f4b85a',steps=9)
# Swept foot moulding sits in the beveled riser, without changing its footprint.
chased('Tarnished threshold rail',[(-.72,-.425,.286,.018,.027),(-.645,-.482,.296,.019,.018),(-.20,-.484,.279,.016,.021),(.05,-.475,.291,.011,.018),(.51,-.485,.302,.015,.022),(.688,-.454,.307,.011,.024)],'#875229','#dbad62',steps=20)
# Large value planes on the original carved masonry. Existing UV,
# fractured chiselling, flora, threshold, lichen and roots all remain.
stone_count=0
for o in parts(root):
 if o in accents:continue
 n=o.name.lower();m=o.data;pig=m.color_attributes.get('Pigment')
 if not pig or 'moss-weathered stone' not in m.materials[0].name:continue
 changed.add(o.name);T=o.matrix_local
 for v in m.vertices:
  x,y,z=T@v.co;oldc=tuple(pig.data[v.index].color[:3]);j=v.index
  sky=smooth((z-.10)/2.12);patina=.5+.5*sin(7.4*x+1.8*z+2.9*y)
  side=clamp(.32+.45*v.normal.z-.17*v.normal.y)
  c=mix('#2c454e','#8aa6a2',.08+.23*sky+.33*side+.16*patina)
  if 'impost' in n or 'raised threshold' in n:c=mix(c,'#b4af8e',.28+.34*side)
  if 'leaf seal' in n:c=mix(c,'#89b999',.38)
  if 'voussoir' in n:c=mix(c,'#d0bb8f',.22*side+.17*sky)
  # Retain the original darkened cracks and chipped sides.
  strength=clamp((oldc[0]+oldc[1]+oldc[2])/.68)
  c=mix(oldc,c,.68);c=grade(c,.58+.63*strength)
  pig.data[j].color=(*c,1);stone_count+=1
 m.update()
# Divide the crowns into broad painterly planes. Assign the color of each
# existing leaf from its bough's exposure, rather than random pixel glitter.
leaves={}
for r in trees:
 tw=r['landmark']=='twisted_oak'
 ob=next(o for o in parts(r) if 'densely sculpted leaf canopy' in o.name)
 m=ob.data;T=ob.matrix_local;pig=m.color_attributes['Pigment'];changed.add(ob.name)
 assert len(m.vertices)%9==0 and m.uv_layers.active
 for i in range(0,len(m.vertices),9):
  x,y,z=T@m.vertices[i].co
  high=smooth((z-1.54)/1.50)
  edge=smooth((abs(x+.12)+abs(y-.19)*.82-.38)/1.04)
  facing=smooth((-.72*x-.46*y+z-1.72)/1.36)
  patch=.5+.5*sin(3.4*x-2.7*y+1.56*z+.4*sin(x*5.3+4.2*y))
  lift=clamp(.43*high+.22*edge+.19*facing+.16*patch)
  base=mix('#362e39' if tw else '#152d3c','#9a4334' if tw else '#25705d',smooth((lift-.13)/.46))
  base=mix(base,'#f49443' if tw else '#8dae59',smooth((lift-.59)/.37)*(.64+.36*patch))
  edgegold=smooth((lift-.68)/.30)*(.44+.56*patch)
  for j,key in enumerate((.54,.77,.84,.72,.91,1.19,.82,1.21,.94)):
   prior=tuple(pig.data[i+j].color[:3])
   tint=mix(base,'#ffe48b' if tw else '#c4d879',edgegold*(.32 if j==7 else .12 if j in (4,5,6,8) else .03))
   pig.data[i+j].color=(*grade(mix(prior,tint,.84),key*(.83+.32*lift)),1.)
 m.update();leaves[r['landmark']]=len(m.vertices)//9
bpy.context.view_layer.update()
assert sum(leaves.values())==6215 and stone_count>1000 and len(accents)>=20
for name,v in old.items():
 o=bpy.data.objects[name]
 if name in changed:assert sig(o,False)==shape0[name],name
 else:assert sig(o)==v,name
drift=max(abs(oldbounds[j][i]-bounds(roots[k])[j][i]) for k,oldbounds in bounds0.items() for j in range(2) for i in range(3))
assert drift<1e-5,drift
root['votive_ironwork']=True
audit=dict(originalMeshes=len(old),untouchedMeshes=len(old)-len(changed),paintedMasonryVertices=stone_count,closedFittings=len(accents),triangles=sum(len(p.vertices)-2 for o in accents for p in o.data.polygons),originalLeaves=leaves,maxBoundsDrift=drift,originalGeometryUVExact=True,otherLandmarksExact=9)
print('LANTERN ARCH AUDIT '+json.dumps(audit),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
