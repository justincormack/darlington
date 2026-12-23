"""Did faster rectangle reads translate into a faster stream?"""
from run import DATA, save, csv, defaultdict, median, ratio


def contrast():
    d = defaultdict(list)
    with (DATA/'queries.csv').open() as f:
        for row in csv.DictReader(f):
            if row['kind']!='current' or row['caller']!='early':
                continue
            if int(row['round']) < 5:
                continue
            for scope in ('query','total'):
                key = tuple(row[k] for k in ('width','stride','queries','left'))
                d[key,scope,row['layout']].append(int(row[scope])/int(row['reps']))
    rows = []
    for (k,scope,layout),pad in sorted(d.items()):
        if layout=='pad':
            tight = d[k,scope,'tight']
            rows.append([*k,scope,median(pad),median(tight),*ratio(pad,tight)])
    save('query-effects','width stride queries left scope pad_ns tight_ns ratio lo hi',rows)


if __name__=='__main__':
    contrast()
