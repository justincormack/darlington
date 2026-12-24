# Decisions before scoring

Use 32 loopback connections, one worker, no HTTP or request logging,
32 private mutable keys and two shared immutable sets. Each thread
issues on its assigned sockets against one common clock. The unaided
choice from the plan is to avoid resizing the output buffer after
a large response. Consider a bounded policy with at most another
48 KiB of spare space per live connection. No unbounded retention.

Calibration changes that priority. At 160k large-mix requests/s the
two-thread sender fell behind. Four client cores kept up. Some runs
waited about 200 µs per request, the time to the next send on the
same socket, and about 40 ms for the final response. Test the
TCP_NODELAY option on accepted data sockets. Compare CPU cost and
service capacity too. Retain the allocation question as the second
opportunity, subject to actual resize counts.

Use per-connection shuffled blocks with 100 requests, seed 101 for
calibration, 107 for samples, 111 for ordinary training and 112 for
shifted training. Development uses 201–299. Separate evaluation seeds
start at 1001 for ordinary, 2001 for histories and 3001 for retraining.

## Freeze before evaluation

Select N, the socket policy alone. H eliminated the conditions for
repeated resizes but the 1.5 MiB extra idle capacity brought no
development gain, even integrated. The controlled two-command
case predicts that N will prevent a high latency mode on ordinary
traffic. It may cost CPU when A combines queued replies. Expect
a smaller PGO effect on request time and no major retraining gain.

Use 48k and 128k/s. The first second already fills every session
buffer in H. Each second of busy traffic has 128,000 scheduled
arrival slots and about 1,280 observations in the top percentile.
Use nine fresh nine-second blocks per comparison, retaining full
one-second histograms. This changes the proposed 90 seconds per
round to prioritise repeated restarts and aligned 3 s phases. Keep
90 s continuous A/N comparisons for both ordinary and changing
traffic to test how much the shorter runs miss. Treat these as
single paired checks. Do not infer long-run performance of PGO
from short trials. Also try two workers on the same shift.

Use seeds 1001–1009 for ordinary fixed-rate runs and 2001–2009 for
the three histories. Compare within the same round. Look for a
return of small-hit p99 to within max(5 µs, 20%) of the corresponding
time control for at least two consecutive one-second windows. Report
the full window series when modes switch. Use independent shifted
training, then 3001–3009 for testing the effect of retraining.

## Follow-up after the first steady rounds

Seed 1001 switched from 17 µs small second-level p99 to over 600 µs
partway through low A, and to over 250 µs at second eight in busy B.
Add continuous 90-second checks on B and P at 128k with the same
inputs as the A/N sustained pair. Also check all four at 48k on
seed 4104. Single runs, separate from the nine paired comparisons.
Use a slow-window count (>100 µs p99) to describe persistence.
Inspect controls before attributing any particular noisy window.

## Before retraining

Use a shifted training schedule with a middle third of large replies,
the same nominal rate and length as the original training, with seed
112 replacing 111. Reuse each matching instrumentation executable
with a new raw destination. Neither a PGO profile trained on A nor
request volume alone controlled the long ACK wait. Expect little
benefit from changing proportions and keep N. Compare Y with B and
Z with P on four matched builds under the new seeds. Leave H out
because even the large-reply development runs gave no clear benefit.

## Contention and follow-ups

Retain N seed 2009 in the burst scores. Its fourth measured second
saw unusual sibling activity and high send lag. Repeat it separately.
On A 4101, the first 90-second ordinary observation, the worker sibling
was busy for 9% of ticks including 71% across seconds 76–80. N 4101
timed out twice while other work was running. Both aborts are recorded
in data/long/aborted.txt. Wait for that work to finish and require
12 seconds of low system pressure before resuming. N then completed.
Repeat A with that gate too. These runs cannot replace the original
observations or resolve causality on their own.
