"""Exercise the same release executable, outside profile collection."""
from run13 import *

def client():
    return socket.create_connection(('127.0.0.1',31992),5)

def read(s,expected):
    b=bytearray()
    while len(b)<len(expected):
        chunk=s.recv(len(expected)-len(b))
        assert chunk
        b.extend(chunk)
    assert b==expected,(len(b),b[:40])

def check(a):
    samples=[]
    for workers in [1,2]:
        with server(a,workers) as pid:
            with client() as s:
                s.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
                v=b'a\r\n\xff\x00b'
                for part in [b's',b'et short 5 0 6\r',b'\n'+v[:2],v[2:]+b'\r\n']:
                    s.sendall(part)
                    time.sleep(.003)
                read(s,b'STORED\r\n')
                value=b'VALUE short 5 6\r\n'+v+b'\r\n'
                s.sendall(b'get empty short short\r\nget missing\r\n')
                read(s,value*2+b'END\r\nEND\r\n')
                for n in [1,16383,16384,16385,32768,65537]:
                    body=b'z'*n
                    s.sendall(f'set x 4 0 {n}\r\n'.encode()+body+b'\r\nget x\r\n')
                    result=f'VALUE x 4 {n}\r\n'.encode()+body+b'\r\nEND\r\n'
                    read(s,b'STORED\r\n'+result)
                # Back up the reader and update the key after the first response
                # was composed. Recover all queued replies in order.
                s.sendall(b'get x\r\n'*80+b'set x 4 0 3\r\nnew\r\nget x\r\n')
                time.sleep(.05)
                read(s,result*80+b'STORED\r\nVALUE x 4 3\r\nnew\r\nEND\r\n')
                s.sendall(b'get short\r\n'*100)
            # Make the end of the deliberately cancelled request observable.
            with socket.create_connection(('127.0.0.1',31993),2) as admin:
                for _ in range(200):
                    if stats(admin)['session_buffer_byte']==32768:break
                    time.sleep(.005)
                else:raise AssertionError('session still live')
            with client() as s:
                s.sendall(b'get x\r\n')
                read(s,b'VALUE x 4 3\r\nnew\r\nEND\r\n')
            samples.append(dict(arm=a,sha=sha(W/a),workers=workers,queued=80))
    save('fixtures-'+a,samples)

if __name__=='__main__':
    for a in sys.argv[1:]:check(a)
