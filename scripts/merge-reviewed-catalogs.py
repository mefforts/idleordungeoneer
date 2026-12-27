"""Integrate exact reviewed catalog payloads from independent immutable commits.

A catalog's BGL3 dictionary is commit-specific. Restore its inner stream
using precisely that commit, validate its complete original GLB digest,
then repack all catalogs against one fresh local dictionary. Reject
unreviewed catalog changes; unrelated decoded payloads must be bit-identical.
Usage: python scripts/merge-reviewed-catalogs.py hero=COMMIT heroCombat=COMMIT
"""
import gzip,hashlib,json,re,runpy,subprocess,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/sculpture'
SHARE=runpy.run_path(str(ROOT/'scripts/share-sculpture-images.py'))
manifest_path=OUT/'manifest.json'
def show(commit,path):
    assert re.fullmatch(r'[0-9a-f]{40}',commit),commit
    return subprocess.check_output(['git','show',f'{commit}:assets/sculpture/{path}'],cwd=ROOT)
def digest(raw):return hashlib.sha256(raw).hexdigest()
def main(args):
    original=json.loads(manifest_path.read_text())
    additions={'emberGuardians','cryptGuardians','riftGuardians'}
    reviewed={}
    prior=(OUT/'shared-images.bin').read_bytes()
    for key,record in original.items():
        packed=(OUT/(key+'.glb.gz')).read_bytes()
        assert digest(packed)==record['sha256'],key
        inner=SHARE['restore_inner'](gzip.decompress(packed),prior)
        assert digest(SHARE['unpack_streams'](inner))==record['restoredSha256'],key
    records=dict(original)
    staged={}
    for arg in args:
        key,commit=arg.split('=',1)
        assert (key in records or key in additions) and key not in reviewed,key
        source=json.loads(show(commit,'manifest.json'))[key]
        payload=show(commit,key+'.glb.gz')
        assert digest(payload)==source['sha256'] and len(payload)==source['bytes'],key
        dictionary=show(commit,'shared-images.bin')
        inner=SHARE['restore_inner'](gzip.decompress(payload),dictionary)
        raw=SHARE['unpack_streams'](inner)
        assert digest(raw)==source['restoredSha256'] and len(raw)==source['glbBytes'],key
        assert key not in original or source['restoredSha256']!=original[key]['restoredSha256'],f'catalog {key} did not actually change'
        packed=SHARE['gz'](inner)
        record=dict(source)
        record.update(bytes=len(packed),sha256=digest(packed))
        record.pop('sharedImageCount',None)
        if inner[:4]==b'BGL2':record['streamPacking']='BGL2'
        else:
            assert inner[:4]==b'glTF',key
            record.pop('streamPacking',None)
        staged[key]=packed
        reviewed[key]=source['restoredSha256']
        records[key]=record
    assert reviewed
    for key,packed in staged.items():(OUT/(key+'.glb.gz')).write_bytes(packed)
    manifest_path.write_text(json.dumps(records,indent=2)+'\n')
    SHARE['main']()
    final=json.loads(manifest_path.read_text())
    assert final.keys()==records.keys()
    for key,record in final.items():
        expected=reviewed[key] if key in reviewed else original[key]['restoredSha256']
        assert record['restoredSha256']==expected,key
        print(('VERIFIED REVIEW' if key in reviewed else 'PRESERVED EXACTLY'),key,expected,flush=True)
if __name__=='__main__':main(sys.argv[1:])
