"""Use identical range loops and clock boundaries for all four stores."""
import random
from measure import (HERE, ROOT, P, emit, native, record, cost, LEAN, output, save,
                     re, sys, disassemble, median, defaultdict)

sys.path.insert(0,str(HERE.parent/'02-property-driven-updates'))
from verify import initial, delta, MASK
from analyse import interval

access = '''
@[extern "read_word"] opaque readWord (xs : @& ByteArray) (i : @& Nat) : UInt64
@[extern "write_word"] opaque writeWord (xs : ByteArray) (i : @& Nat) (x : UInt64) : ByteArray
@[extern "append_word"] opaque appendWord (xs : ByteArray) (x : UInt64) : ByteArray
'''
layouts = {
    'Box': ['Array UInt64','Array.emptyWithCapacity n','xs.push x','xs[i]!','xs.set! i x','xs.size'],
    'Bits': ['FloatArray','FloatArray.emptyWithCapacity n','xs.push (Float.ofBits x)',
             'xs[i]!.toBits','xs.set! i (Float.ofBits x)','xs.size'],
    'Bytes': ['ByteArray','ByteArray.emptyWithCapacity (n*8)','pushLE xs x',
              'readLE xs i','writeLE xs i x','xs.size/8'],
    'Native': ['ByteArray','ByteArray.emptyWithCapacity (n*8)','appendWord xs x',
               'readWord xs i','writeWord xs i x','xs.size/8']
}


def build():
    emit('Codec')
    record('CodecProof','check',[LEAN,'CodecProof.lean'])
    src = access
    for name,args in layouts.items():
        text = (HERE/'Layout.lean.in').read_text()
        for k,v in zip('NAME TYPE MAKE PUSH READ WRITE LEN'.split(),[name,*args]):
            text = text.replace(k,v)
        src += text
    (P/'Storage.lean').write_text((HERE/'Storage.lean.in').read_text().replace('LAYOUTS',src))
    (P/'Storage.ir').write_text(output(LEAN,'-Dtrace.compiler.ir.result=true','-c','Storage.c','Storage.lean',cwd=P))
    exe = native('storage',[P/'Codec.c',P/'Storage.c',HERE/'access.c'],'O3')
    output(exe,'test')
    import subprocess
    from measure import DATA
    bits = subprocess.run([exe,"bits"],capture_output=True,text=True)
    assert bits.returncode and "Bits mismatch" in bits.stdout+bits.stderr
    (DATA/"float-counterexample.txt").write_text(bits.stdout+bits.stderr)
    for k in layouts:
        asm = disassemble(exe,"l_"+k+"_current")
        if k in ["Bytes","Native"]:
            assert "lean_alloc_small_object_core" not in asm
    diag,n = re.subn(r'(\w+ = (?:lean_(?:byte_array|array|float_array)_set|write_word)\((\w+),)',
        r'if (!lean_is_exclusive(\2)) printf("copy "); \1',(P/'Storage.c').read_text())
    assert n>0
    (P/'Probe.c').write_text('extern int printf(const char *, ...);\n'+diag)
    probe = native('probe',[P/'Codec.c',P/'Probe.c',HERE/'access.c'],'O3')
    save('storage-build','module target wall_ns cpu_ns rss_kib',cost)
    return exe,probe


def run():
    exe,probe = build()
    jobs = [(kind,src,caller,fn,s) for kind in ['Box','Bytes','Native']
            for src in (['direct'] if kind=='Box' else ['direct','pack'])
            for caller in ['early','required'] for fn in ['current','snapshot'] for s in [1,16]]
    rng = random.Random(514)
    rows,copies = [],[]
    n = 32768
    for r in range(-1,14):
        rng.shuffle(jobs)
        for kind,src,caller,fn,s in jobs:
            reps = 1 if r<0 else 12
            result = output(probe if r<0 else exe,kind,str(n),str(s),str(reps),caller,fn,src)
            key = [kind,src,caller,fn,s]
            if r<0:
                count = result.count('copy ')
                assert count==(0 if caller=='early' and fn=='current' else reps+3),(key,count)
                copies.append([*key,count/(reps+3),count*8*n//(reps+3)])
            v = list(map(int,result.replace('copy ','').split()))
            a = initial(n,'random',reps+3)
            assert v[-2:]==[a,(a+(reps+3)*delta(n,tuple(range(0,n,s))))&MASK],(key,v)
            assert v[0]==sum(v[1:5])
            if r>=0:
                rows.append([*key,r,reps,*v])
    header = 'layout source caller kernel stride '
    save('storage-copies',header+'copies payload_bytes',copies)
    save('storage',header+'round reps total build update consume release old new',rows)


def analyse():
    from measure import DATA
    import csv
    runs = defaultdict(list)
    with (DATA/'storage.csv').open() as f:
        for d in csv.DictReader(f):
            key = tuple(d[k] for k in 'layout source caller kernel stride'.split())
            for scope in 'total build update consume release'.split():
                runs[key+(scope,)].append(int(d[scope])/int(d['reps']))
    rows = []
    for key,v in sorted(runs.items()):
        assert len(v)==14
        ref = runs[('Box','direct',*key[2:])]
        other = runs[(*key[:3],'snapshot',*key[4:])]
        rows.append([*key,median(v[5:]),*interval(v[5:],ref[5:]),*interval(v[5:],other[5:])])
    save('storage-summary','layout source caller kernel stride scope ns vs_box lo hi effect vs_snapshot low high impact',rows)


if __name__=='__main__':
    if '--analyse' not in sys.argv:
        run()
    analyse()
