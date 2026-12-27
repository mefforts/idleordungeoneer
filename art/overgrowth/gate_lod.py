"""Keep the apertures, glass and torn pennants in both visible tiers."""
import bpy

def prepare_gate(root,parts):
    from bracken_lod import count,join,reduce
    for tier,limit in [('near',10907),('far',3866)]:
        selected=[]
        for src in parts:
            if tier=='far' and src.get('scarlet_vow_detail'):continue
            duplicate=src.copy()
            duplicate.data=src.data.copy()
            src.users_collection[0].objects.link(duplicate)
            selected.append(duplicate)
        # Budget the light and cloth independently so the bottom edges
        # of each tear survive the reduction of the limestone courses.
        trim=[p for p in selected if p.get('pennant') or p.get('acorn')]
        core=[p for p in selected if p not in trim]
        ornament=join(trim)
        if tier=='far' and count(ornament)>1040:reduce(ornament,1032)
        frame=join(core)
        if count(frame)+count(ornament)>limit:reduce(frame,limit-count(ornament)-18)
        gate=join([frame,ornament]);gate.parent=root
        gate.name='weathered_shrine contours '+tier
        gate['sculpture_lod']=tier
        for flag in ('pennant','acorn','scarlet_vow_detail'):
            if flag in gate:del gate[flag]
        gate.data.validate(verbose=False);gate.data.update()
        assert count(gate)<=limit
        print('SCARLET VOW',tier,count(gate),len(gate.data.materials),flush=True)
    for p in parts:bpy.data.objects.remove(p,do_unlink=True)
