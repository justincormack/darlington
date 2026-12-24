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
