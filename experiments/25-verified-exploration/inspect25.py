from measure import *


def show(label):
    b = read(DATA / (label + ".json.gz"))
    for row in b["rows"]:
        print(row["seed"], row["busy"], row["wall"])
        for i, n in enumerate(b["names"]):
            print(n, *[round(med(row, i, j, len(b["names"]) - 1), 3) for j in range(len(row["jobs"]))])


if __name__ == "__main__":
    show("batch")
