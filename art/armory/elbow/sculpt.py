"""Cut a rolled leather couter around the Wayfarer's elbow pivot.

Both layers are part of the original hand slot. Dimensions inside the
surface definitions use millimetres in the forearm rest frame.
"""
from math import sin, cos, pi, radians, exp
from pathlib import Path

import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree


def g(v,c,w):
    return exp(-((v-c)/w)**2)


def profile(rig,side):
    slot="hands."+side
    parts={int(o.name.split("__")[3]):o for o in bpy.data.objects
           if o.get("asset_set")=="wayfarer" and o.get("equip_slot")==slot
           and o.name.startswith("EQ__wayfarer__hands.")}
    elbow,shaft=parts[0],parts[1]
    assert len(elbow.data.vertices)==240 and len(shaft.data.vertices)==414
    assert elbow.parent==rig
    assert len(parts)==11
    upper,lower="upper_arm."+side,"forearm."+side
    bone=rig.data.bones[lower]
    start=bone.head_local
    d=(bone.tail_local-start).normalized()
    q=bone.matrix_local.to_3x3()
    x,z=q @ V((1,0,0)),q @ V((0,0,1))
    incoming=(start-rig.data.bones[upper].head_local).normalized()
    turn=d.rotation_difference(incoming)
    # The outside of the guard follows the average elbow plane through
    # the graver stroke, guard and blade draw. The crease stays open.
    heading=radians(68 if side=="L" else 112)
    sign=1 if side=="L" else -1
    def axis(a):
        return x*cos(heading+a)+z*sin(heading+a)
    tree=BVHTree.FromPolygons([v.co for v in shaft.data.vertices],
                             [tuple(p.vertices) for p in shaft.data.polygons])
    def seat(a):
        # Stop just short of the first binding. Keep the actual tapered
        # vambrace intact under this scalloped and rolled lip.
        distal=55+8*cos(a)+5*cos(2*a)+4.6*sin(2*a)*sign
        point=start+d*(distal*.001)
        hit=tree.ray_cast(point,axis(a),.1)[0]
        assert hit is not None
        return distal,1000*(point-hit).length

    points,weights,colors,faces,materials,tex=[],[],[],[],[],[]
    def vertex(p,w,color):
        points.append(p)
        weights.append(w)
        colors.append((*color,1.))
        return len(points)-1

    def band(rows,n,fn,mt=0,closed=False):
        rings=[[vertex(*fn(v,2*pi*k/n)) for k in range(n)] for v in rows]
        height=len(rows) if closed else len(rows)-1
        for i in range(height):
            a,b=rings[i],rings[(i+1)%len(rows)]
            for j in range(n):
                k=(j+1)%n
                faces.append((a[j],b[j],b[k],a[k]))
                materials.append(mt)
                tex.append(((j/n,i/height),(j/n,(i+1)/height),
                            ((j+1)/n,(i+1)/height),((j+1)/n,i/height)))

    def surface(a,s,adjust=0):
        c=cos(a)
        back=max(c,0)
        crease=max(-c,0)
        side_swell=sin(a)**2
        end,rim=seat(a)
        base=-9-38*back**1.9+39*crease**1.35+3*sin(3*a)*sign
        t=base+(end-base)*s
        shoulder=46-22*back**1.7-6*crease
        edge=rim+2.6
        fullness=6+7*back**2-3.5*crease
        radius=shoulder+(edge-shoulder)*(1-(1-s)**3)
        radius+=fullness*sin(pi*s)**.91
        # Two gently hammered flats and a narrow raised spine break the
        # broad curve. The fold runs out as it nears the inside elbow.
        flatten=.9*side_swell-.63*sin(2*a+.7)*sign
        spine=(3*g(1-c,0,.076)-1.3*g(1-c,.20,.062))*back
        radius+=sin(pi*s)*(.86*spine-flatten)
        radius+=adjust
        return start+(d*t+axis(a)*radius)*.001

    def leather(row,a):
        s,offset,shade=row
        p=surface(a,s,offset)
        c=cos(a)
        seam=g(s,.22+.046*sin(3*a),.038)
        stripe=g(1-c,.22,.083)*g(s,.50,.34)
        wear=g(s,.52+.24*sin(a),.21)
        warm=.28+.32*c+.11*sin(3*a+.4)+.13*wear
        lift=shade*(1-.36*stripe-.12*seam)
        pigment=V((.060,.026,.019)).lerp(V((.17,.070,.034)),max(0,warm))*lift
        if shade>1.2:
            pigment=V((.235,.121,.053))*shade
        if shade<.35:
            pigment=V((.021,.012,.011))*(.77+.22*c)
        return p,0.,pigment

    # A continuous return on both edges gives the leather a visible
    # thickness, including when the arm comes nearly straight.
    profile=[(0,-2.6,.25),(0,.1,.77),(.025,1.9,1.34),(.063,1.9,1.09),
             (.095,.12,.42),(.14,0,.78),(.23,0,.83),(.34,0,1.04),
             (.46,0,1.),(.61,0,.96),(.74,0,.91),(.84,0,.78),
             (.874,-.4,.35),(.906,.5,.67),(.94,2.1,1.31),
             (.975,2.1,1.15),(1,.1,.68),(1,-2.6,.23),
             (.84,-3,.22),(.62,-3,.24),(.37,-3,.26),(.17,-3,.23)]
    band(profile,28,leather,closed=True)

    def padded(row,a):
        t,r,w,light=row
        direction=axis(a)
        pose=d.lerp(incoming,w).normalized()
        across=direction.lerp(turn @ direction,w).normalized()
        radius=r+.8*sin(4*a+.13*t)+.34*sin(8*a-.07*t)
        p=start+(.001*t)*pose+across*(.001*radius)
        return p,w,V((.024,.030,.044))*(light*(1+.19*sin(a-.13*t)))

    # Place the ends of the gusset inside the existing cloth and cuff.
    # The two central ribs share weight through the bend.
    band([(-56,35,1.,.38),(-42,43,1.,.47),(-31,44,.91,.8),
          (-24,46,.84,1.04),(-16,44,.76,.43),(-11,46,.69,.91),
          (-5,44,.58,.52),(3,45,.40,.81),(16,42,.17,.62),(33,39,0.,.40)],
          20,padded)

    # Round brass escutcheons sit on the side flats above the binding.
    # The socket is wider than the pin, so the fastener survives reduction.
    for angle in (-1.32,1.32):
        s=.50
        anchor=surface(angle,s)
        tangent=(surface(angle+.025,s)-surface(angle-.025,s)).normalized()
        length=(surface(angle,s+.02)-surface(angle,s-.02)).normalized()
        normal=length.cross(tangent).normalized()
        assert normal.dot(axis(angle))>.65
        up=tangent.cross(normal).normalized()
        def rivet(row,a):
            h,width=row
            side_vec=up*cos(a)-tangent*sin(a)
            p=anchor+(normal*h+side_vec*width)*.001
            return p,0.,(1.,1.,1.)
        band([(-2.,6.8),(.3,7.6),(2.8,6.2),(3.7,4.6),(4.7,.14)],10,rivet,1)

    mesh=bpy.data.meshes.new("Wayfarer • elbow cup and padded hinge "+side)
    mesh.from_pydata(points,[],faces)
    mesh.materials.append(bpy.data.materials["Wayfarer • laminated welt leather"])
    mesh.materials.append(bpy.data.materials["Brass"])
    uv=mesh.uv_layers.new(name=getattr(shaft.data.uv_layers.active,"name","UVMap"))
    for poly,coords,index in zip(mesh.polygons,tex,materials,strict=True):
        poly.material_index=index
        poly.use_smooth=True
        for k,val in zip(poly.loop_indices,coords,strict=True):
            uv.data[k].uv=val
    layer=mesh.color_attributes.new(name="Pigment",type="FLOAT_COLOR",domain="POINT")
    for v,col in zip(layer.data,colors,strict=True):
        v.color=col
    mesh.color_attributes.active_color=layer
    mesh.update()
    old=elbow.data
    elbow.data=mesh
    elbow.vertex_groups.clear()
    fore=elbow.vertex_groups.new(name=lower)
    arm=elbow.vertex_groups.new(name=upper)
    for i,w in enumerate(weights):
        if w<1:fore.add([i],1.-w,'REPLACE')
        if w>0:arm.add([i],w,'REPLACE')
    assert old.users==0
    bpy.data.meshes.remove(old)
    assert not mesh.validate(verbose=False)
    assert any(m.type=="ARMATURE" and m.object==rig for m in elbow.modifiers)
    print("COUTER",side,len(points),len(faces),flush=True)
    return elbow


def sculpt(path,rig):
    assert rig.get("portrait_vow") and not rig.get("rolled_couters")
    assert Path(bpy.data.filepath).resolve()!=path.resolve()
    before={o.name:o.data.as_pointer() for o in bpy.data.objects if o.type=="MESH"}
    edited={profile(rig,side).name for side in ("L","R")}
    for name,pointer in before.items():
        assert (bpy.data.objects[name].data.as_pointer()!=pointer)==(name in edited)
    assert len(before)==sum(o.type=="MESH" for o in bpy.data.objects)
    assert len(bpy.data.actions)==21 and len(rig.data.bones)==213
    rig["rolled_couters"]=True
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False,check_existing=False)


def compact(rig):
    """One continuous wall per compact bracer. Work only in an export copy."""
    for side in ("L","R"):
        slot="hands."+side
        objects=[o for o in bpy.data.objects if o.type=="MESH"
                 and o.get("asset_set")=="wayfarer" and o.get("equip_slot")==slot]
        parts={int(o.name.split("__")[3]):o for o in objects
               if o.name.startswith("EQ__wayfarer__hands.")}
        assert len(parts)==11 and len(objects)==14
        elbow=parts[0]
        upper,lower="upper_arm."+side,"forearm."+side
        bone=rig.data.bones[lower]
        start=bone.head_local
        d=(bone.tail_local-start).normalized()
        q=bone.matrix_local.to_3x3()
        x,z=q @ V((1,0,0)),q @ V((0,0,1))
        incoming=(start-rig.data.bones[upper].head_local).normalized()
        turn=d.rotation_difference(incoming)
        heading=radians(68 if side=="L" else 112)
        sign=1 if side=="L" else -1
        n=10
        points,weights,colors,faces,indices=[],[],[],[],[]
        def station(j,a):
            c=cos(a)
            back=max(0,c)
            front=max(0,-c)
            flat=sin(a)**2
            lead=3.5*sin(2*a)*sign
            paint=V((.068,.027,.017)).lerp(V((.155,.066,.032)),
                                          .41+.29*c+.18*sin(3*a+.4))
            # Tuck the welt into the blue undersleeve. The outer hinge
            # turns down behind the elbow. The inside is cut away high.
            if j<8:
                t,r,w,light=[
                    (-59,31,1,.32),
                    (-44,46.5,1,.56),
                    (-38-2*back,48,.94,1.26),
                    (-10-24*back+13*front,49-4*back+1.8*flat,.51-.42*back,.69),
                    (10-15*back+12*front,54+1.5*back-6*front,.13-.13*back,1.05),
                    (31+lead,55-6*front-4*back,.0,.93),
                    (51+lead+5*c,55-5*front-3*back,.0,1.23),
                    (56+lead+5*c,51-4*front-3*back,.0,.55)
                ][j]
                return t,r,w,paint*light
            if j==20:
                return 194+6*sin(a)*sign,22,0.,paint*.27
            # Retain both brass edges of each helically wound strap.
            # Stitch the binding directly to the shaft along shared
            # vertices. The hidden backs and separate pins are HD only.
            band,k=divmod(j-8,4)
            t=94+44*band+(0,3.2,14,17.2)[k]+12*sin(a+.22)*sign
            r=47.5-.127*(t-94)+1.4*sin(2*a+.3)+(0.,2.65,2.45,-.25)[k]
            return t,r,0.,paint*(.64,.93,.88,.60)[k]

        for j in range(21):
            for i in range(n):
                a=i*2*pi/n
                t,r,w,col=station(j,a)
                axis=x*cos(heading+a)+z*sin(heading+a)
                across=axis.lerp(turn @ axis,w).normalized()
                along=d.lerp(incoming,w).normalized()
                points.append(start+.001*(t*along+r*across))
                colors.append((*col,1.))
                weights.append(w)
                if j>0:
                    a0=(j-1)*n+i
                    a1=(j-1)*n+(i+1)%n
                    faces.append((a0,a0+n,a1+n,a1))
                    indices.append(1 if j in (9,11,13,15,17,19)
                                   else 2 if j in (10,14,18) else 0)
        # Separate only the colour seams. Both copies have identical
        # positions and weights so the binding stays seated through motion.
        rim={}
        for f,material in enumerate(indices):
            if not material:
                continue
            for i in faces[f]:
                if i not in rim:
                    rim[i]=len(points)
                    points.append(points[i])
                    weights.append(weights[i])
                    colors.append((1.,1.,1.,1.))
            faces[f]=tuple(rim[i] for i in faces[f])
        mesh=bpy.data.meshes.new("Wayfarer • continuous combat sleeve "+side)
        mesh.from_pydata(points,[],faces)
        for name in ("Wayfarer • laminated welt leather","Brass","Darkleather"):
            mesh.materials.append(bpy.data.materials[name])
        uv=mesh.uv_layers.new(name=elbow.data.uv_layers.active.name)
        for k,(face,index) in enumerate(zip(mesh.polygons,indices,strict=True)):
            j,i=divmod(k,n)
            face.material_index=index
            face.use_smooth=True
            coords=((i/n,j/20),(i/n,(j+1)/20),((i+1)/n,(j+1)/20),((i+1)/n,j/20))
            for loop,coord in zip(face.loop_indices,coords,strict=True):
                uv.data[loop].uv=coord
        layer=mesh.color_attributes.new(name="Pigment",type="FLOAT_COLOR",domain="POINT")
        for v,col in zip(layer.data,colors,strict=True):
            v.color=col
        mesh.color_attributes.active_color=layer
        mesh.update()
        assert not mesh.validate(verbose=False)
        elbow.data=mesh
        elbow.vertex_groups.clear()
        fore=elbow.vertex_groups.new(name=lower)
        arm=elbow.vertex_groups.new(name=upper)
        for i,w in enumerate(weights):
            if w<1:fore.add([i],1-w,"REPLACE")
            if w>0:arm.add([i],w,"REPLACE")
        # Pre-budget the remaining glove at the original play distances.
        # The usual per-part decimator can then leave every loop intact.
        for o in objects:
            if o in parts.values():
                continue
            o.data.calc_loop_triangles()
            count=len(o.data.loop_triangles)
            limit=90 if count>500 else 43
            mod=o.modifiers.new("Glove contour","DECIMATE")
            mod.ratio=limit/count
            mod.use_collapse_triangulate=True
            bpy.ops.object.select_all(action='DESELECT')
            o.hide_set(False)
            o.hide_viewport=False
            o.select_set(True)
            bpy.context.view_layer.objects.active=o
            while list(o.modifiers).index(mod)>0:
                bpy.ops.object.modifier_move_up(modifier=mod.name)
            bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.batch_remove(ids=[parts[k] for k in range(1,11)])
        bpy.context.view_layer.update()
        print("COMPACT",side,len(points),2*len(faces),flush=True)
