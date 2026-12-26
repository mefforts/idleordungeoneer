"""Blackglass bespoke pauldrons and breastplate relief, cut to the existing rig.

This pass replaces the three wardrobe sets' generic shoulder shapes with
separate sewn leather, hammered steel and astral alloy shell constructions.
Each component retains its original modular slot and exported bone attachment.
The existing anatomical cuirass remains intact; relief is fitted against its
actual bind-space mesh using ray casting, rather than floating flat decals.
"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from core import *
from mathutils.bvhtree import BVHTree
rest()
# Existing textile under-sleeves and their original weights remain.
erase(lambda o:o.get('asset_set') in ('wayfarer','oathbound','riftwarden') and
      str(o.get('equip_slot','')).startswith('shoulders.') and
      'Tailored upper sleeve' not in o.name and 'Upper sleeve sewn welt' not in o.name)

def blade_shell(name,fun,kit,slot,bone,base,edge,nu=24,nv=15,thick=.005):
    verts=[];uvs=[];faces=[];mats=[];stride=(nu+1)*(nv+1)
    for inside in (False,True):
        for j in range(nv+1):
            t=j/nv
            for i in range(nu+1):
                u=-1+2*i/nu;p,rad=fun(u,t)
                verts.append(tuple(p-thick*rad if inside else p))
                uvs.append((i/nu,t))
    for layer in (0,1):
        for j in range(nv):
            for i in range(nu):
                a=layer*stride+j*(nu+1)+i;b=a+nu+1
                f=(a,a+1,b+1,b);faces.append(f if layer==0 else f[::-1]);mats.append(0)
    for j in range(nv):
        for i in (0,nu):
            a=j*(nu+1)+i;b=a+nu+1
            faces.append((a,b,b+stride,a+stride));mats.append(1)
    for j in (0,nv):
        for i in range(nu):
            a=j*(nu+1)+i;faces.append((a,a+1,a+1+stride,a+stride));mats.append(1)
    ob=mesh(name,verts,faces,base,kit,slot,bone,uvs,closed=True)
    ob.data.materials.append(bpy.data.materials[edge])
    for f,m in zip(ob.data.polygons,mats):f.material_index=m
    return ob

def shoulder_fun(bone,kit,layer,side):
    b=rig.data.bones[bone];origin=b.head_local.copy();direction=(b.tail_local-origin).normalized();L=b.length
    outer=Vector((1 if side=='L' else -1,0,.45))
    outer=(outer-direction*outer.dot(direction)).normalized()
    front=Vector((0,-1,0));front=(front-direction*front.dot(direction)-outer*front.dot(outer)).normalized()
    # The shield shoulder is slightly wider and protects farther down the arm;
    # the other shoulder is lighter for an unrestricted weapon swing.
    guard=1.07 if side=='L' else .94
    if kit=='wayfarer':
        specs=[(-.18,.39,.082,1.86),(.18,.62,.069,1.68)]
    elif kit=='oathbound':
        specs=[(-.22,.42,.108,1.96),(.17,.59,.093,1.86),(.39,.79,.080,1.66)]
    else:
        specs=[(-.21,.36,.103,1.92),(.12,.55,.087,1.84),(.32,.72,.076,1.70)]
    start,end,radius,spread=specs[layer]
    def surface(u,t):
        a=u*spread
        # Hand-cut outline: a curved outer ridge, taper at the front/back
        # hinges and a scalloped lower rim. It is a thick, curved shell.
        notch=(.055 if kit=='wayfarer' else .09)*abs(u)**1.7
        v=mix(start+notch,end-notch,t)
        if layer==0:v+=t**3*(.080*gauss(u,.0,.27)-.018*gauss(u,.64,.10))
        elif kit=='riftwarden':v+=t**4*.10*gauss(u,-.16,.28)
        radial=(cos(a)*outer+sin(a)*front)
        crown=.018 if layer==0 and kit!='wayfarer' else .006
        r=radius*guard*(.86+.18*sin(pi*t))*(1-.09*abs(u)**2)
        r+=crown*gauss(u,.0,.21)*sin(pi*t)**.7
        # Gather the crown back into the padded shoulder rather than leaving
        # an exposed tubular opening facing the neck in active poses.
        if layer==0:r*=.30+.70*smooth(t/.38)
        if kit=='riftwarden' and layer==0:r+=.010*gauss(u,.45,.16)*sin(pi*t)
        p=origin+direction*(v*L)+radial*r
        return p,radial
    return surface

def rim(name,fun,kit,slot,bone,material,width,kind='hem'):
    ts=[i/20 for i in range(21)]
    if kind=='hem':coords=[(-1+2*t,.94) for t in ts]
    elif kind=='crown':coords=[(-1+2*t,.10) for t in ts]
    elif kind=='keel':coords=[(.0,.12+.72*t) for t in ts]
    elif kind=='front':coords=[(.90,.12+.76*t) for t in ts]
    else:coords=[(-.90,.12+.76*t) for t in ts]
    pts=[]
    for u,t in coords:
        p,rad=fun(u,t);pts.append(p+rad*(width*.55))
    pathmesh(name,pts,[width]*len(pts),[width*.56]*len(pts),material,kit,slot,bone,steps=32,n=8,normal=(0,-1,0))

for kit in ('wayfarer','oathbound','riftwarden'):
    for side in ('L','R'):
        slot='shoulders.'+side;bone='upper_arm.'+side
        base,edge=('Leather','Darkleather') if kit=='wayfarer' else ('Iron','Brass') if kit=='oathbound' else ('Blackiron','Silver')
        count=2 if kit=='wayfarer' else 3
        for layer in range(count-1,-1,-1):
            fun=shoulder_fun(bone,kit,layer,side)
            label=kit+' • '+side+' '+['forged crown','articulated upper lame','articulated lower lame'][layer]
            blade_shell(label,fun,kit,slot,bone,base,edge,thick=.007 if kit=='wayfarer' else .0045)
            rim(label+' • rolled hem',fun,kit,slot,bone,edge,.0042 if layer==0 else .0030)
            if layer==0:
                rim(label+' • crown welt',fun,kit,slot,bone,edge,.0028,'crown')
                for s in ('front','back'):rim(label+' • fitted side edge '+s,fun,kit,slot,bone,edge,.0028,s)
                if kit!='wayfarer':
                    rim(label+' • medial ridge',fun,kit,slot,bone,edge,.0034,'keel')
                    for u in (-.70,.70):
                        for t in (.22,.78):
                            p,r=fun(u,t);p+=r*.004
                            ellipsoid(label+' • peened fastening',p,(.0055,.0055,.0055),edge,kit,slot,bone,seg=12,rows=6)
                else:
                    for i in range(13):
                        u=-.83+i*1.66/12
                        p,r=fun(u,.85);q,_=fun(u+.028,.91)
                        p+=r*.003;q+=r*.003
                        pathmesh(label+' • saddle seam stitch '+str(i),[p,q],[.0017,.0017],[.0012,.0012],'Wayfarer • faded flax cloth stitch',kit,slot,bone,steps=4,n=6)
                # Riftward alloy plates have a narrow recessed moonstone-like
                # seam; the bright fissure is part of the equipment, not FX.
                if kit=='riftwarden':
                    for sign in (-1,1):
                        pts=[]
                        for j in range(9):
                            t=.25+j*.49/8;u=sign*(.21+.075*sin(pi*j/8));p,r=fun(u,t);pts.append(p+r*.003)
                        pathmesh(label+' • pale inlaid seam '+str(sign),pts,[.0022]*9,[.0014]*9,'soul',kit,slot,bone,steps=16,n=8,normal=(0,-1,0))

def bvh_for(objects):
    verts=[];polys=[]
    for ob in objects:
        offset=len(verts);verts.extend(ob.matrix_world@v.co for v in ob.data.vertices)
        polys.extend(tuple(offset+i for i in p.vertices) for p in ob.data.polygons)
    return BVHTree.FromPolygons(verts,polys,all_triangles=False)

def surface(tree,x,z,offset=.005):
    hit,normal,_,_=tree.ray_cast(Vector((x,-1,z)),Vector((0,1,0)),2)
    if hit is None:raise RuntimeError('Relief outside chest surface: '+str((x,z)))
    return hit+Vector((0,-offset,0))
def breast_weight(v):
    t=smooth((v.z-1.16)/.17);return {'spine':1-t,'chest':t}
def projected_path(tree,title,coords,kit,material,width=.0035,offset=.006):
    pts=[surface(tree,x,z,offset) for x,z in coords]
    pathmesh(title,pts,[width]*len(pts),[width*.58]*len(pts),material,kit,'chest',breast_weight,steps=max(10,len(pts)*5),n=8,normal=(0,-1,0))
def relief(tree,title,outline,kit,base,edge,offset=.009):
    cx=sum(a for a,b in outline)/len(outline);cz=sum(b for a,b in outline)/len(outline)
    # Radial raised relief, thick metal perimeter, and closed rear face.
    n=len(outline);verts=[tuple(surface(tree,cx,cz,offset+.007))]
    verts.extend(tuple(surface(tree,x,z,offset)) for x,z in outline)
    verts.extend(tuple(surface(tree,x,z,.003)) for x,z in outline)
    verts.append(tuple(surface(tree,cx,cz,.003)));faces=[];mi=[]
    for i in range(n):
        a=1+i;b=1+(i+1)%n;c=a+n;d=b+n
        faces += [(0,a,b),(a,c,d,b),(2*n+1,d,c)];mi += [0,1,0]
    ob=mesh(title,verts,faces,base,kit,'chest',breast_weight,closed=True)
    ob.data.materials.append(bpy.data.materials[edge])
    for p,i in zip(ob.data.polygons,mi):p.material_index=i
    projected_path(tree,title+' • raised bevel',outline+[outline[0]],kit,edge,.0028,offset+.002)

# Remove only the older frontal decoration; retain its actual anatomical cuirass,
# original back plate, lower abdominal armor, belt and material construction.
erase(lambda o:o.get('asset_set')=='oathbound' and o.get('equip_slot')=='chest' and
      any(s in o.name for s in ('Oath crest swept wing','Oathbound central oath inlaid spear','Engraved ascending oath ray','Secondary dark forged incision')))
oath_shell=[o for o in bpy.data.objects if o.get('asset_set')=='oathbound' and o.get('equip_slot')=='chest' and 'anatomically forged' in o.name]
assert len(oath_shell)==1
tree=bvh_for(oath_shell)
outline=[(0,1.400),(.041,1.374),(.052,1.316),(.031,1.275),(0,1.246),(-.031,1.275),(-.052,1.316),(-.041,1.374)]
relief(tree,'Oathbound • riveted shield-shaped oath signet',outline,'oathbound','Blackiron','Brass',.010)
projected_path(tree,'Oathbound • fractured spear of the oath',[(0,1.266),(0,1.322),(-.007,1.335),(0,1.379),(.007,1.335),(0,1.322)],'oathbound','Brass',.0035,.022)
for sign in (-1,1):
    projected_path(tree,'Oathbound • sweeping hammered laurel '+str(sign),[(sign*.026,1.287),(sign*.068,1.280),(sign*.105,1.309),(sign*.129,1.350),(sign*.116,1.392)],'oathbound','Brass',.0035,.007)
    for j in range(3):
        x=sign*(.075+j*.021);z=1.298+j*.028
        projected_path(tree,'Oathbound • laurel relief notch '+str(sign)+'.'+str(j),[(x,z),(x+sign*.018,z+.013),(x+sign*.009,z+.028)],'oathbound','Brass',.0025,.008)

# Riftwarden's prior ribs are replaced by a restrained lunar emblem, with an
# enamel-like central dark plate and broad crescent-shaped curved inlay.
erase(lambda o:o.get('asset_set')=='riftwarden' and o.get('equip_slot')=='chest' and
      any(s in o.name for s in ('Riftwarden segmented keel crest','Riftward rib crest','Soulglass keel split','Raised relief rib','Oath mark')))
rift_shell=[o for o in bpy.data.objects if o.get('asset_set')=='riftwarden' and o.get('equip_slot')=='chest' and
            (o.name.startswith('EQ__riftwarden__chest__00__') or o.name.startswith('EQ__riftwarden__chest__12__') or o.name.startswith('EQ__riftwarden__chest__25__'))]
assert len(rift_shell)==3
tree=bvh_for(rift_shell)
outline=[(0,1.427),(.038,1.383),(.047,1.321),(.027,1.263),(0,1.231),(-.027,1.263),(-.047,1.321),(-.038,1.383)]
relief(tree,'Riftwarden • polished starfall breastplate inset',outline,'riftwarden','Blackiron','Silver',.012)
core_outline=[(0,1.393),(.015,1.353),(.010,1.314),(0,1.284),(-.010,1.314),(-.015,1.353)]
relief(tree,'Riftwarden • faceted captive moonstone',core_outline,'riftwarden','soul','Silver',.023)
for sign in (-1,1):
    projected_path(tree,'Riftwarden • crescent sweep '+str(sign),[(sign*.026,1.263),(sign*.071,1.277),(sign*.113,1.317),(sign*.132,1.369),(sign*.111,1.404),(sign*.065,1.417)],'riftwarden','Silver',.0045,.008)
    projected_path(tree,'Riftwarden • inset constellation arm '+str(sign),[(sign*.045,1.304),(sign*.076,1.329),(sign*.093,1.365),(sign*.078,1.387)],'riftwarden','soul',.0026,.010)

scene['wardrobe_refinement']='Bespoke two/three-layer closed pauldron shells with layered welds, seam stitching, articulated arm weights, and fitted chest relief.'
rig.animation_data.action=bpy.data.actions['Idle • drawn weapon'];scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
