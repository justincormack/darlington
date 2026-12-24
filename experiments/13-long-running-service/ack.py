"""Ordered pairs on the same socket. Vary arrival spacing and receiver ACK policy."""
from run13 import *

def measure(a):
    with server(a) as pid:
        for gap,policy in [(True,0),(False,0),(False,1),(False,None)]:
            with socket.create_connection(('127.0.0.1',31992),2) as s:
                s.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
                pairs=[]
                for _ in range(24):
                    if policy is not None:
                        s.setsockopt(socket.IPPROTO_TCP,socket.TCP_QUICKACK,policy)
                    t=time.monotonic_ns()
                    if gap:
                        s.sendall(b'get absent\r\n')
                        time.sleep(.00025)
                        s.sendall(b'get absent\r\n')
                    else:
                        s.sendall(b'get absent\r\n'*2)
                    t1=time.monotonic_ns()
                    reply=b''
                    while len(reply)<10:
                        x=s.recv(10-len(reply))
                        assert x
                        reply+=x
                    assert reply==b'END\r\nEND\r\n'
                    pairs.append([t1-t,time.monotonic_ns()-t1])
                save(f'ack-{a}-{int(gap)}-{policy}',pairs)
                print(a,gap,policy,np.median(pairs,axis=0),flush=True)

if __name__=='__main__':
    for a in sys.argv[1:]:measure(a)
