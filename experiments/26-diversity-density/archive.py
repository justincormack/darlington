"""Bundle the per-source measurements without retaining native builds."""

from common import *


def bundle(name):
    folder = DATA / name
    file = DATA / (name + ".json.gz")
    rows = {p.name: read(p) for p in sorted(folder.glob("*.json.gz"))}
    assert rows
    write(file, rows)
    assert rows == read(file)
    print(name, len(rows))


def unpack(name):
    file = DATA / (name + ".json.gz")
    for key, r in read(file).items():
        assert Path(key).name == key and key.endswith(".json.gz")
        path = DATA / name / key
        if path.exists():
            assert read(path) == r
        else:
            write(path, r)


if __name__ == "__main__":
    for name in sys.argv[2:] or ["builds", "eval"]:
        {"pack": bundle, "extract": unpack}[sys.argv[1]](name)
