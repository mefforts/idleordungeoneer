"""Distance geometry for the native folded oak sprays."""
import bpy
def lower_crown(mesh,groups,name):
    # One triangle removed from each stem cross-section. The branch bends
    # and all six outer corners of every leaf remain in both detail levels.
    verts=[];faces=[];colors=[];uv=[]
    pigment=mesh.color_attributes['Pigment'];uvs=mesh.uv_layers.active
    uvby=[None]*len(mesh.vertices)
    for l in mesh.loops:uvby[l.vertex_index]=tuple(uvs.data[l.index].uv)
    def keep(i):
        verts.append(tuple(mesh.vertices[i].co))
        colors.append(tuple(pigment.data[i].color));uv.append(uvby[i])
    cursor=0
    for k in range(groups):
        for blades in (7,7,7,5,7,5,5,7):
            b=len(verts)
            for ring in range(3):
                for j in (0,1,3):keep(cursor+4*ring+j)
                if ring:
                    for j in range(3):
                        a=b+3*(ring-1)+j;c=b+3*(ring-1)+(j+1)%3
                        faces.append((a,c,c+3,a+3))
            faces.extend(((b+2,b+1,b),(b+6,b+7,b+8)))
            cursor+=12
            for i in range(blades):
                b=len(verts)
                for j in (0,1,3,5,7,9):keep(cursor+j)
                for f in ((0,1,5),(1,2,4),(1,4,5),(2,3,4)):faces.append(tuple(b+j for j in f))
                cursor+=11
    assert cursor==len(mesh.vertices)
    lo=bpy.data.meshes.new(name+' distance folded sprays')
    lo.from_pydata(verts,[],faces);lo.update();lo.materials.append(mesh.materials[0])
    assert not lo.validate(verbose=True)
    pv=lo.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');lo.color_attributes.active_color=pv
    for i,c in enumerate(colors):pv.data[i].color=c
    lay=lo.uv_layers.new(name='UVMap')
    for l in lo.loops:lay.data[l.index].uv=uv[l.vertex_index]
    for poly in lo.polygons:poly.use_smooth=True
    assert sum(len(p.vertices)-2 for p in lo.polygons)==312*groups
    return lo
