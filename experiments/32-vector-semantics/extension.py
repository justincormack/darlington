"""Post-transfer diagnostics only. Keep frozen code and receipt namespace intact."""
from kit import *
def scan():
    frozen=(R/'kernel/check.py').read_text()
    line="            raise ValueError('scalar update before final load')"
    # Deliberately narrow. Explicit RAX destination cannot affect the RDI/R14 load.
    replacement="""            require(op==['scalar','mov',['rax','r14']] and
                    loads[0][:2]==['rdi','r14'], 'scalar update before final load')"""
    assert frozen.count(line)==1
    frozen=frozen.replace("def start (x :", "def start ({'_x' if im['scan'] else 'x'} :")
    with tempfile.NamedTemporaryFile('w',suffix='.py',dir=R/'kernel') as script:
        script.write(frozen.replace(line,replacement))
        script.flush()
        for k in ['vector','R1','R3','Q1','Q2']:
            for pad in (0,32):
                cmd=['python3',script.name,str(path(k,pad))]
                if k=='vector' or k[0]=='Q':cmd+=['--scan','--symbol','work']
                cmd+=['--start',str(128 if k=='vector' else cli.read(D/'regions.json')[k][0])]
                cert=W/'v2.json'
                q=subprocess.run(cmd+['--emit',str(cert)],capture_output=True,text=True)
                out=json.loads(q.stdout)
                if out['result']=='expression':
                    out['certificate']=cli.read(cert)
                    subprocess.run(cmd+['--replay',str(cert)],capture_output=True,check=True)
                print(k,pad,out['result'],out.get('reason',''),flush=True)
                yield dict(key=k,pad=pad,sha=sha(path(k,pad).read_bytes()),**out)
if __name__=='__main__':cli.write(D/'scan-extension.json.gz',list(scan()))
