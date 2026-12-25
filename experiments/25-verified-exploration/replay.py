from evaluation import *


def wait_for(k):
    for _ in range(360):
        if (DATA / (k + ".json.gz")).exists():
            return
        time.sleep(1)
    raise RuntimeError(k)


def recheck(j):
    b, cpu = j
    os.sched_setaffinity(0, {cpu})
    wait_for("B" + str(b))
    checked("B" + str(b))
    wait_for("A" + str(b))
    agent_replay(b, cpu)


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(2) as p:
        list(p.map(recheck, [(1, 6), (2, 7)]))
    recheck((3, 6))
