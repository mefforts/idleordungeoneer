"""Prepare the native bracken at both game distances without deleting the smallest stems."""
import bpy
def count(ob):return sum(len(t.vertices)-2 for t in ob.data.polygons)
def join(parts):
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:p.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    bpy.ops.object.join()
    return parts[0]
def reduce(ground,n):
    bpy.ops.object.select_all(action='DESELECT');ground.select_set(True);bpy.context.view_layer.objects.active=ground
    d=ground.modifiers.new('Retain stone and moss relief','DECIMATE')
    d.ratio=min(1,n/count(ground));d.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=d.name)
def distant(parts):
    xyz=[];uv=[];colors=[];faces=[]
    for ob in parts:
        me=ob.data;T=ob.matrix_local
        by=[None]*len(me.vertices)
        for loop in me.loops:by[loop.vertex_index]=tuple(me.uv_layers.active.data[loop.index].uv)
        pigment=me.color_attributes['Pigment']
        def take(i):
            xyz.append(T@me.vertices[i].co);colors.append(tuple(pigment.data[i].color));uv.append(by[i])
        coil=ob.get('fiddleheads')
        n=13 if coil else 4;b=len(xyz)
        for ring in range(n):
            for j in (0,1,3):take(8*ring+j)
            if ring:
                for j in range(3):
                    a=b+3*(ring-1)+j;c=b+3*(ring-1)+(j+1)%3
                    faces.append((a,c,c+3,a+3))
        faces.extend(((b+2,b+1,b),(b+3*n-3,b+3*n-2,b+3*n-1)))
        if not coil:
            for k in range(13):
                b=len(xyz)
                for j in (0,2,4,6,8,10):take(28+13*k+j)
                for f in ((0,1,5),(1,2,4),(1,4,5),(2,3,4)):faces.append(tuple(b+j for j in f))
    lo=bpy.data.meshes.new('Distance bracken venation')
    lo.from_pydata(xyz,[],faces);lo.update();lo.materials.append(parts[0].data.materials[0])
    assert not lo.validate(verbose=True)
    pv=lo.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');lo.color_attributes.active_color=pv
    for i,c in enumerate(colors):pv.data[i].color=c
    lay=lo.uv_layers.new(name='UVMap')
    for l in lo.loops:lay.data[l.index].uv=uv[l.vertex_index]
    for poly in lo.polygons:poly.use_smooth=True
    out=bpy.data.objects.new('Distance bracken',lo);parts[0].users_collection[0].objects.link(out);out.parent=parts[0].parent
    assert count(out)==2238
    return out
def prepare_bracken(root,parts):
    blades=[p for p in parts if p.get('folded_fern')]
    bed=[p for p in parts if not p.get('folded_fern')]
    assert len(blades)==31 and len(bed)==27
    main=join(bed);reduce(main,1830)
    low=main.copy();low.data=main.data.copy();main.users_collection[0].objects.link(low);reduce(low,653)
    low=join([low,distant(blades)])
    main=join([main,*blades])
    for tier,ob,limit in [('near',main,8500),('far',low,2964)]:
        ob.name='woodland_ferns contours '+tier;ob.parent=root
        ob['sculpture_lod']=tier;ob['fiddleheads']=3
        ob.data.validate(verbose=False);ob.data.update()
        assert count(ob)<=limit
        print('WOODLAND BRACKEN',tier,count(ob),flush=True)
