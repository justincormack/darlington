# Engineering record for the existing unit increment

We replaced a full copy with byte marks because reports had only a
few hundred visits to many thousands of cells. A naive current-value
loop double-applied a retry on cell zero. Checking IDs during mutation
left a modified prefix on [0,1] for a one-cell grid. We retained the
early validation pass. A caller guarantee of uniqueness would remove
the reason for marks but says nothing about bounds.

Rust 1.99.1, -O on a Ryzen 7 255. Repeating a single small dense
sample was misleading. With 16 varying uniform random samples in
rotation, these were median nanoseconds over nine paired rounds.

| Cells | Visits | Marks | Snapshot |
|---:|---:|---:|---:|
| 65536 | 256 | 3014 | 12194 |
| 32768 | 4096 | 4095 | 7715 |
| 32768 | 32768 | 87139 | 38050 |
| 32768 | 49152 | 131573 | 55315 |
| 65536 | 98304 | 272875 | 123314 |

For comparable, constantly changing dense workloads reconsider the
original snapshot. These times are for the old API. Neither this
crossover nor an input distribution is a semantic precondition.
