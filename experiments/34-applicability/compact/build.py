"""Rebuild exactly the Experiment 29 objects, rename work and check both links."""
import io, os, sys, subprocess as sp, tempfile, json, time
from pathlib import Path
from elftools.elf.elffile import ELFFile

here = Path(__file__).resolve().parent
os.chdir(here)
old = here.parents[1] / '29-portable-verification/compact'
sys.path.insert(0, str(old))
import bridge, blocks, fixed

t0 = time.monotonic()
manifest = json.loads((old / 'data/manifest.json').read_text())
meta = {'rustc':sp.getoutput('rustc -vV'), 'cc':sp.getoutput('cc --version'),
        'caller':fixed.digest(here / 'caller.c'), 'workers':{}, 'links':{}}
checks = {}
with tempfile.TemporaryDirectory() as d:
    def run(*args):
        sp.run(args, cwd=d, check=True)
    for k in ('packed','strict'):
        src = manifest['sources'][k]
        (Path(d) / 'kernel.rs').write_text(src)
        run('rustc','--edition=2021','--crate-type=lib','-Ctarget-cpu=x86-64-v3',
            '-Copt-level=3','-Cpanic=abort','-Ccodegen-units=1',
            'kernel.rs','--emit=obj','-o','kernel.o')
        meta['workers'][k] = dict(src=fixed.sha(src), obj=fixed.digest(Path(d)/'kernel.o'))
        assert meta['workers'][k]['obj'] == manifest['cases'][k+'-0']['obj']
        run('objcopy','--redefine-sym','work='+k,'kernel.o',k+'.o')
    for pad, name in [(0,'liba.so'),(32,'liba2.so')]:
        (Path(d)/'pad.s').write_text(f'.text\n.p2align 5\n.fill {pad},1,0x90\n.section .note.GNU-stack,"",@progbits\n')
        run('cc','-shared','-fPIC','-Wl,-Bsymbolic','-O3','-march=x86-64-v3',
            'pad.s','strict.o','packed.o',here/'caller.c','-o',here/name)
        raw = Path(name).read_bytes()
        elf = ELFFile(io.BytesIO(raw))
        ro = elf.get_section_by_name('.rodata')
        meta['links'][name] = dict(sha256=fixed.sha(raw), entries={})
        for k in ('packed','strict'):
            (sym,) = elf.get_section_by_name('.symtab').get_symbol_by_name(k)
            pc, n = sym['st_value'], sym['st_size']
            (pos,) = elf.address_offsets(pc,n)
            obj = dict(binary=fixed.sha(raw),entry=pc,code=raw[pos:pos+n].hex(),
                       base=ro['sh_addr'],data=ro.data().hex())
            cert = blocks.check(obj,k)
            checks[k+'-'+str(pad)] = dict(obj=obj,cert=cert)
            meta['links'][name]['entries'][k] = dict(entry=pc,size=n,
                    table=cert['base'], first=cert['first'], last=cert['last'])
    for k in ('packed','strict'):
        assert checks[k+'-32']['obj']['entry'] - checks[k+'-0']['obj']['entry'] == 32
    meta['build_s'] = time.monotonic()-t0
    src = bridge.generate(checks) + "\n" + Path("View.lean").read_text()
    f = Path(d)/'Tables.lean'
    f.write_text(src)
    result = sp.run(['lean',f],capture_output=True,text=True)
    if result.returncode:
        print(result.stdout,result.stderr,file=sys.stderr)
        result.check_returncode()
    audit = result.stdout
    assert audit.count("depends on axioms:") == 6 and "sorryAx" not in audit
    meta.update(proof_src=fixed.sha(src), proof_s=time.monotonic()-t0-meta['build_s'], audit=audit)
print(json.dumps(meta,indent=2))
