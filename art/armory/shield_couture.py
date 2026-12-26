"""Original Blackglass shield engraving and relief. Rework the existing
forged kite shield front only; all native wrist, grip, harness, weapon
sockets, rear plate and authored motion retain their exact geometry."""
import bpy,bmesh,sys,math,re,json,hashlib,struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import pi,sin,cos,exp
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import rig,scene,mesh,pathmesh,ellipsoid
assert not rig.get('shield_couture_v1')
boneCount=len(rig.data.bones);assert boneCount in (193,213)
oldact=rig.animation_data.action;oldframe=scene.frame_current
tracks=[(t,t.mute) for t in rig.animation_data.nla_tracks]
for t,_ in tracks:t.mute=True
rig.animation_data.action=None
for p in rig.pose.bones:p.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
def sig(o):
 h=hashlib.sha256()
 for v in o.data.vertices:
  h.update(struct.pack('<3f',*v.co))
  for w in v.groups:h.update(struct.pack('<If',w.group,w.weight))
  h.update(b'\xff')
 for p in o.data.polygons:h.update(struct.pack('<II',len(p.vertices),p.material_index));h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
 return h.hexdigest()
shield=[o for o in bpy.data.objects if o.type=='MESH' and o.get('asset_set')=='weapons' and o.get('equip_slot')=='shield']
assert shield
print('ORIGINAL SHIELD PARTS '+json.dumps([(o.name,len(o.data.vertices),[m.name for m in o.data.materials]) for o in shield]),flush=True)
panel=[o for o in shield if not re.search('rim|rivet|strap|inlay|filigree|gem|stud|emblem|crest|herald|oath mark|shield boss|grip|brace|mount|band|collar|handle|retention',o.name,re.I)]
assert panel
# Prefer the actual broad panel, not the small raised decorative boss.
outer=max(panel,key=lambda o: (max(v.co.x for v in o.data.vertices)-min(v.co.x for v in o.data.vertices))*(max(v.co.z for v in o.data.vertices)-min(v.co.z for v in o.data.vertices)))
assert len(outer.data.vertices)>20
old=[o for o in shield if o!=outer and re.search('emblem|inlay|filigree|herald|crest|oath mark|shield boss|central.*gem|central.*stud',o.name,re.I) and not re.search('grip|strap|retention|mount|brace|rim',o.name,re.I)]
print('SHIELD PANEL',outer.name,'REWORKED FACE MOTIFS',[o.name for o in old],flush=True)
assert len(old)==4,[(o.name) for o in old]
other={o.name:sig(o) for o in bpy.data.objects if o.type=='MESH' and o not in old and o!=outer}
rest={b.name:b.matrix_local.copy() for b in rig.data.bones}
for o in old:bpy.data.objects.remove(o,do_unlink=True)
def make_tree(o):
 return BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
tree=make_tree(outer)
coord=[v.co.copy() for v in outer.data.vertices]
lo=Vector([min(v[i] for v in coord) for i in range(3)]);hi=Vector([max(v[i] for v in coord) for i in range(3)])
cx=(lo.x+hi.x)/2;cz=lo.z+(hi.z-lo.z)*.59
wx=(hi.x-lo.x)*.5;hz=(hi.z-lo.z)*.5
assert .09<wx<.30 and .15<hz<.40,(list(lo),list(hi))
def sample(x,z):
 hit,n,i,d=tree.ray_cast(Vector((x,-1.2,z)),Vector((0,1,0)),2.4)
 assert hit is not None,(x,z)
 return hit
def G(x,c,w):return exp(-((x-c)/w)**2)
# Actual old front panel is enriched sufficiently to hold engraved forms.
# Keep the rear face and edges at their original exact geometry.
bm=bmesh.new();bm.from_mesh(outer.data)
if len(bm.faces)<4500:bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=1,use_grid_fill=True)
bm.normal_update()
changed=0;maxdepth=0
for v in bm.verts:
 x,z=v.co.x,v.co.z;u=(x-cx)/wx;t=(z-cz)/hz
 if abs(u)>.86 or abs(t)>.85:continue
 q,n,_,_=tree.ray_cast(Vector((x,-1.2,z)),Vector((0,1,0)),2.4)
 if q is None or v.co.y-q.y>.0025:continue
 # Two opposing engraved arcs with shallow taper and fine chased border.
 groove=G(abs(u),.68-.27*t*t,.045)*G(t,.04,.55)
 branch=G(abs(u),.52-.18*abs(t),.032)*G(t,-.12,.47)
 depth=.0027*groove+.0015*branch
 if depth>.00005:v.co.y+=depth;changed+=1;maxdepth=max(maxdepth,depth)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(outer.data);bm.free();outer.data.update()
assert changed>8,(changed,outer.name,len(outer.data.vertices))
tree=make_tree(outer)
# One coherent closed jeweled-relief surface per heraldic piece, seated
# every vertex to the existing curved shield; no floating decals.
def relief(name,outline,base,edge,depth):
 pts=[Vector((cx+wx*u,cz+hz*t)) for u,t in outline]
 center=sum(pts,Vector((0,0)))/len(pts);boundary=[]
 for a,b in zip(pts,pts[1:]+pts[:1]):
  for j in range(5):boundary.append(a.lerp(b,j/5))
 N=len(boundary);R=8;V=[];F=[];UV=[];mats=[]
 for back in (False,True):
  for row in range(R+1):
   r=max(.001,row/R)
   for p in boundary:
    q=center.lerp(p,r);h=sample(q.x,q.y)
    raiseby=depth*(1-.80*r*r)+.0006
    V.append((h.x,h.y+(.002 if back else -raiseby),h.z));UV.append((.5+(q.x-cx)/(2*wx),.5+(q.y-cz)/(2*hz)))
 S=N*(R+1)
 for back in (False,True):
  off=S if back else 0
  for row in range(R):
   for j in range(N):
    a=off+row*N+j;b=off+row*N+(j+1)%N;q=(a,b,b+N,a+N)
    F.append(q[::-1] if back else q);mats.append(1 if not back and row>=R-2 else 0)
 F.extend([tuple(reversed(range(N))),tuple(S+j for j in range(N))]);mats.extend([0,0])
 for j in range(N):
  a=R*N+j;b=R*N+(j+1)%N;F.append((a,b,b+S,a+S));mats.append(1)
 ob=mesh(name,V,F,base,'weapons','shield','weapon.L',UV,closed=True)
 ob.data.materials.append(bpy.data.materials[edge])
 for f,m in zip(ob.data.polygons,mats):f.material_index=m
 ob['original_shield_chasing']=True
 return ob
def line(name,coords,w,mat):
 pts=[]
 for u,t in coords:
  h=sample(cx+wx*u,cz+hz*t);h.y-=w*.70;pts.append(h)
 ob=pathmesh(name,pts,[w]*len(pts),[w*.58]*len(pts),mat,'weapons','shield','weapon.L',steps=max(15,len(pts)*6),n=8,normal=(0,-1,0))
 ob['original_shield_chasing']=True
# Original heraldry: broken celestial blade, two swept ash-feather
# fragments, and a small opposing point. The design avoids a familiar
# real-world insignia and remains recognisable at combat scale.
relief('Shield • Blackglass fractured spear relief',[(-.055,.65),(.13,.42),(.105,.12),(.19,-.04),(.09,-.28),(0,-.61),(-.10,-.32),(-.16,-.05),(-.085,.16),(-.17,.43)],'Blackiron','Silver',.010)
for s in (-1,1):
 relief('Shield • Blackglass swept fractured pinion '+str(s),[(s*.19,.39),(s*.52,.45),(s*.64,.23),(s*.50,.13),(s*.59,-.01),(s*.40,-.14),(s*.42,-.34),(s*.20,-.25),(s*.27,.07)],'Iron','Brass',.0075)
 line('Shield • chased secondary pinion vein '+str(s),[(s*.29,.29),(s*.48,.27),(s*.34,.09),(s*.46,-.02),(s*.28,-.21)],.0019,'Brass')
 for j,t in enumerate((.49,-.39)):
  h=sample(cx+s*wx*(.30 if j==0 else .21),cz+hz*t);h.y-=.003
  o=ellipsoid('Shield • Blackglass seated bronze pin '+str(s)+'.'+str(j),h,(.0045,.0028,.0045),'Brass','weapons','shield','weapon.L',seg=12,rows=8);o['original_shield_chasing']=True
relief('Shield • terminal fractured silver point',[(-.10,-.58),(0,-.74),(.10,-.58),(0,-.50)],'Blackiron','Silver',.006)
# Exact unchanged non-front hardware and skin; new relief only uses the
# existing rigid weapon socket. No hand contact or collision data altered.
for name,h in other.items():
 ob=bpy.data.objects[name];assert sig(ob)==h,name
assert len(rig.data.bones)==boneCount and all(b.matrix_local==rest[b.name] for b in rig.data.bones)
new=[o for o in bpy.data.objects if o.get('original_shield_chasing')]
assert len(new)==10 and all(len(o.vertex_groups)==1 and o.vertex_groups[0].name=='weapon.L' for o in new)
rig['shield_couture_v1']=True
for t,m in tracks:t.mute=m
rig.animation_data.action=oldact
if oldact and getattr(oldact,'slots',None):rig.animation_data.action_slot=oldact.slots[0]
scene.frame_set(oldframe);bpy.context.view_layer.update()
print('NATIVE SHIELD COUTURE '+json.dumps({'frontPanel':outer.name,'removedMotifs':len(old),'shapedVertices':changed,'maxEngravingDepth':maxdepth,'newParts':len(new),'exactUnchangedParts':len(other),'boneCount':boneCount,'gripAndHarnessExact':True}),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
