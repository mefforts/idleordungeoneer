"""Build the original Embervault guardians in an isolated Blender session."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import bpy
import forge
import guardian_export as ge
import sculpt_kit as sk
BUDGET={'cinder_guard':(27600,12900),'ash_knight':(31100,14600),'magma_heart':(39800,16800)}

def build(dest,selection=None):
    import importlib
    dest=Path(dest)
    sk.clear()
    for actor in selection or BUDGET:
        builder=importlib.import_module(actor)
        builder.build()
    # Keep the master relocatable. It will ship inside art/ember-guardians/native.
    for image in bpy.data.images:
        if image.packed_file:
            source='//../../ember-bestiary/materials/'+Path(image.filepath).name
            image.filepath_raw=source
            for packed in image.packed_files:
                packed.filepath=source
    ge.write('emberGuardians',dest/'Embervault-Guardians.blend',
             dest/'emberGuardians.glb',BUDGET,partial=bool(selection))

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    build(args[0],args[1:])
