"""Apply the frozen intervention to reconstructed exact binaries."""
from reserve import *
import importlib.util
spec=importlib.util.spec_from_file_location('newloop','repair/loop.py')
new=importlib.util.module_from_spec(spec)
spec.loader.exec_module(new)
assert sha(Path('repair/loop.py'))=='f319c5114f0ef6441bae0a26c9f744fd3b158f0452386f41b16bd9673d4757c4'
for group in sys.argv[1:]:
    for rec in map(json.loads,(out/(group+'.jsonl')).read_text().splitlines()):
        tag,arch=rec['tag'],rec['arch']
        isa='arm' if arch==Y else 'x86'
        for pad,link in zip((0,32),rec['links']):
            exe=Path('build')/group/tag/arch/f'bench{pad}'
            assert sha(exe)==link['hash']
            mp=Path(link['proof']['map'])
            if tag=='Rtarget': mp=Path('repair/A-x86-2.json')
            elif tag=='Mtarget': mp=Path('repair/D-x86.json')
            elif 'base' in mp.parts and 'workers' in mp.parts:
                trial={'Aretry':'-2','Bretry':'-2','Acommon':'-1','Ccommon':'-1'}.get(tag,'')
                if mp.name=='port.control.json': trial='-1'
                mp=Path('repair')/(tag[0]+'-'+isa+trial+'.json')
            result=validate(exe,mp,new)
            print(json.dumps(dict(tag=tag,arch=arch,pad=pad,hash=link['hash'],**result)),flush=True)
