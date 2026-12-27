"""Reopen Broken Hours, check its packed art and re-export from the editable rigs.

blender -b art/rift-bestiary/native/Broken-Hours.blend --python-exit-code 1 \
  -P art/rift-bestiary/code/review_hours.py -- build/hours/riftGuardians.glb
"""
from pathlib import Path
import sys
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'guardians'))
import guardian_export as ge

SPECIES={
    'rift_watcher':(128,10,18700,10500),
    'star_eater':(163,14,34200,15900),
    'unmade':(168,22,41300,19000)
}

def check(output):
    assert not bpy.data.libraries
    images=[i for i in bpy.data.images if i.type=='IMAGE']
    assert len(images)==10
    for image in images:
        assert image.packed_file and image.packed_file.size>0,image.name
    rigs={o['creature']:o for o in bpy.context.scene.objects if o.type=='ARMATURE'}
    assert set(rigs)==set(SPECIES)
    assert len(bpy.data.actions)==15
    for name,rig in rigs.items():
        parts=[p for p in rig.children_recursive if p.type=='MESH']
        assert (len(parts),len(rig.data.bones))==SPECIES[name][:2]
        assert all(o.data.color_attributes.get('Pigment') for o in parts)
        for label in ge.CLIPS:
            clip=bpy.data.actions[name+' • '+label]
            assert clip.frame_range[1]>clip.frame_range[0]
        print(name,len(parts),'editable parts',len(rig.data.bones),'bones')
    ge.export('riftGuardians',output,{key:spec[2:] for key,spec in SPECIES.items()})

if __name__=='__main__':
    check(Path(sys.argv[sys.argv.index('--')+1]))
