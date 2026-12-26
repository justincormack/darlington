"""Optional sibling activity monitor. Run concurrently with search."""
from context27 import *
def observe(pid):
    rows=[]
    while Path('/proc',pid).exists():
        rows.append([time.time()]+[sibling(i) for i in range(4,8)])
        time.sleep(1)
    write(DATA/'sibling.json.gz',rows)
if __name__=='__main__':observe(sys.argv[1])
